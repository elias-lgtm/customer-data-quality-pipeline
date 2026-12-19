<?php
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');

$dbPath = __DIR__ . '/../data/community.sqlite';
if (!is_dir(dirname($dbPath))) {
    mkdir(dirname($dbPath), 0770, true);
}
$pdo = new PDO('sqlite:' . $dbPath, options: [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
]);
$pdo->exec('PRAGMA foreign_keys = ON');
$pdo->exec("
CREATE TABLE IF NOT EXISTS volunteers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    skill_area TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS community_needs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT NOT NULL,
    required_volunteers INTEGER NOT NULL CHECK(required_volunteers > 0),
    status TEXT NOT NULL DEFAULT 'open',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    volunteer_id INTEGER NOT NULL REFERENCES volunteers(id),
    need_id INTEGER NOT NULL REFERENCES community_needs(id),
    status TEXT NOT NULL DEFAULT 'assigned',
    assigned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TEXT,
    UNIQUE(volunteer_id, need_id)
);
");

function respond(int $status, mixed $data): never {
    http_response_code($status);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    exit;
}

function body(): array {
    $raw = file_get_contents('php://input');
    $parsed = json_decode($raw ?: '{}', true);
    if (!is_array($parsed)) respond(400, ['error' => 'Request body must be a JSON object.']);
    return $parsed;
}

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';

try {
    if ($method === 'GET' && $path === '/health') {
        respond(200, ['status' => 'ok']);
    }

    if ($method === 'POST' && $path === '/volunteers') {
        $data = body();
        $name = trim((string)($data['full_name'] ?? ''));
        $email = strtolower(trim((string)($data['email'] ?? '')));
        $skill = trim((string)($data['skill_area'] ?? ''));
        if ($name === '' || $skill === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
            respond(422, ['error' => 'Provide a name, valid email and skill area.']);
        }
        $stmt = $pdo->prepare('INSERT INTO volunteers(full_name,email,skill_area) VALUES(:name,:email,:skill)');
        $stmt->execute([':name' => $name, ':email' => $email, ':skill' => $skill]);
        respond(201, ['id' => (int)$pdo->lastInsertId(), 'full_name' => $name, 'email' => $email, 'skill_area' => $skill]);
    }

    if ($method === 'GET' && $path === '/volunteers') {
        $stmt = $pdo->query('SELECT id,full_name,email,skill_area,active,created_at FROM volunteers ORDER BY full_name');
        respond(200, $stmt->fetchAll());
    }

    if ($method === 'POST' && $path === '/needs') {
        $data = body();
        $title = trim((string)($data['title'] ?? ''));
        $description = trim((string)($data['description'] ?? ''));
        $location = trim((string)($data['location'] ?? ''));
        $required = filter_var($data['required_volunteers'] ?? null, FILTER_VALIDATE_INT);
        if ($title === '' || $description === '' || $location === '' || $required === false || $required < 1) {
            respond(422, ['error' => 'Invalid community need details.']);
        }
        $stmt = $pdo->prepare('INSERT INTO community_needs(title,description,location,required_volunteers) VALUES(?,?,?,?)');
        $stmt->execute([$title, $description, $location, $required]);
        respond(201, ['id' => (int)$pdo->lastInsertId(), 'title' => $title, 'status' => 'open']);
    }

    if ($method === 'GET' && $path === '/needs') {
        $stmt = $pdo->query('SELECT * FROM community_needs ORDER BY created_at DESC');
        respond(200, $stmt->fetchAll());
    }

    if ($method === 'POST' && $path === '/assignments') {
        $data = body();
        $volunteerId = filter_var($data['volunteer_id'] ?? null, FILTER_VALIDATE_INT);
        $needId = filter_var($data['need_id'] ?? null, FILTER_VALIDATE_INT);
        if (!$volunteerId || !$needId) respond(422, ['error' => 'volunteer_id and need_id are required.']);

        $pdo->beginTransaction();
        $volunteer = $pdo->prepare('SELECT id FROM volunteers WHERE id=? AND active=1');
        $volunteer->execute([$volunteerId]);
        $need = $pdo->prepare('SELECT id,required_volunteers,status FROM community_needs WHERE id=?');
        $need->execute([$needId]);
        $needRow = $need->fetch();
        if (!$volunteer->fetch() || !$needRow || $needRow['status'] !== 'open') {
            $pdo->rollBack();
            respond(404, ['error' => 'Active volunteer or open community need not found.']);
        }
        $count = $pdo->prepare("SELECT COUNT(*) FROM assignments WHERE need_id=? AND status='assigned'");
        $count->execute([$needId]);
        if ((int)$count->fetchColumn() >= (int)$needRow['required_volunteers']) {
            $pdo->rollBack();
            respond(409, ['error' => 'The community need has enough assigned volunteers.']);
        }
        $insert = $pdo->prepare('INSERT INTO assignments(volunteer_id,need_id) VALUES(?,?)');
        $insert->execute([$volunteerId, $needId]);
        $id = (int)$pdo->lastInsertId();
        $pdo->commit();
        respond(201, ['assignment_id' => $id, 'status' => 'assigned']);
    }

    if ($method === 'GET' && $path === '/dashboard') {
        $sql = "
          SELECT n.id,n.title,n.location,n.required_volunteers,
                 SUM(CASE WHEN a.status='assigned' THEN 1 ELSE 0 END) AS assigned_count
          FROM community_needs n LEFT JOIN assignments a ON a.need_id=n.id
          GROUP BY n.id ORDER BY n.created_at DESC
        ";
        respond(200, $pdo->query($sql)->fetchAll());
    }

    if ($method === 'POST' && preg_match('#^/assignments/(\d+)/complete$#', $path, $matches)) {
        $id = (int)$matches[1];
        $stmt = $pdo->prepare("UPDATE assignments SET status='completed', completed_at=CURRENT_TIMESTAMP WHERE id=? AND status='assigned'");
        $stmt->execute([$id]);
        if ($stmt->rowCount() !== 1) respond(404, ['error' => 'Active assignment not found.']);
        respond(200, ['assignment_id' => $id, 'status' => 'completed']);
    }

    respond(404, ['error' => 'Route not found.']);
} catch (PDOException $error) {
    if ($pdo->inTransaction()) $pdo->rollBack();
    if (str_contains(strtolower($error->getMessage()), 'unique constraint')) {
        respond(409, ['error' => 'Duplicate volunteer or assignment.']);
    }
    respond(500, ['error' => 'Database operation failed.']);
}
