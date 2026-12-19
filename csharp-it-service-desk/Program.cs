using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<DeskDb>(options =>
    options.UseSqlite(builder.Configuration.GetConnectionString("Desk")
        ?? "Data Source=service-desk.db"));
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<DeskDb>();
    db.Database.EnsureCreated();
}

app.UseSwagger();
app.UseSwaggerUI();

app.MapGet("/health", () => Results.Ok(new { status = "ok" }));

app.MapPost("/tickets", async (CreateTicket request, DeskDb db) =>
{
    if (string.IsNullOrWhiteSpace(request.Title) || string.IsNullOrWhiteSpace(request.Description))
        return Results.ValidationProblem(new Dictionary<string, string[]> {
            ["title"] = ["Title and description are required."]
        });

    var ticket = new Ticket
    {
        Title = request.Title.Trim(),
        Description = request.Description.Trim(),
        ReporterEmail = request.ReporterEmail.Trim().ToLowerInvariant(),
        Priority = request.Priority,
        Status = TicketStatus.Open,
        CreatedAt = DateTimeOffset.UtcNow,
        DueAt = DateTimeOffset.UtcNow.AddHours(request.Priority switch {
            TicketPriority.Critical => 4,
            TicketPriority.High => 12,
            TicketPriority.Normal => 48,
            _ => 120
        })
    };
    db.Tickets.Add(ticket);
    await db.SaveChangesAsync();
    return Results.Created($"/tickets/{ticket.Id}", TicketView.From(ticket));
});

app.MapGet("/tickets", async (TicketStatus? status, DeskDb db) =>
{
    var query = db.Tickets.AsNoTracking().AsQueryable();
    if (status.HasValue) query = query.Where(t => t.Status == status.Value);
    var tickets = await query.OrderByDescending(t => t.CreatedAt).ToListAsync();
    return Results.Ok(tickets.Select(TicketView.From));
});

app.MapGet("/tickets/{id:int}", async (int id, DeskDb db) =>
{
    var ticket = await db.Tickets.AsNoTracking().Include(t => t.Comments)
        .FirstOrDefaultAsync(t => t.Id == id);
    return ticket is null ? Results.NotFound() : Results.Ok(new {
        ticket.Id, ticket.Title, ticket.Description, ticket.ReporterEmail,
        ticket.Priority, ticket.Status, ticket.CreatedAt, ticket.DueAt,
        ticket.ResolvedAt,
        Comments = ticket.Comments.OrderBy(c => c.CreatedAt)
    });
});

app.MapPost("/tickets/{id:int}/comments", async (int id, AddComment request, DeskDb db) =>
{
    var ticket = await db.Tickets.FindAsync(id);
    if (ticket is null) return Results.NotFound();
    if (string.IsNullOrWhiteSpace(request.Body)) return Results.BadRequest("Comment cannot be empty.");
    var comment = new TicketComment {
        TicketId = id, Author = request.Author.Trim(), Body = request.Body.Trim(),
        CreatedAt = DateTimeOffset.UtcNow
    };
    db.TicketComments.Add(comment);
    await db.SaveChangesAsync();
    return Results.Created($"/tickets/{id}", comment);
});

app.MapPatch("/tickets/{id:int}/status", async (int id, ChangeTicketStatus request, DeskDb db) =>
{
    var ticket = await db.Tickets.FindAsync(id);
    if (ticket is null) return Results.NotFound();

    var allowed = ticket.Status switch
    {
        TicketStatus.Open => new[] { TicketStatus.InProgress, TicketStatus.Cancelled },
        TicketStatus.InProgress => new[] { TicketStatus.Resolved, TicketStatus.Cancelled },
        TicketStatus.Resolved => new[] { TicketStatus.Closed, TicketStatus.InProgress },
        TicketStatus.Closed => Array.Empty<TicketStatus>(),
        TicketStatus.Cancelled => Array.Empty<TicketStatus>(),
        _ => Array.Empty<TicketStatus>()
    };
    if (!allowed.Contains(request.Status))
        return Results.Conflict($"Transition from {ticket.Status} to {request.Status} is not allowed.");

    ticket.Status = request.Status;
    ticket.ResolvedAt = request.Status == TicketStatus.Resolved ? DateTimeOffset.UtcNow : ticket.ResolvedAt;
    ticket.UpdatedAt = DateTimeOffset.UtcNow;
    await db.SaveChangesAsync();
    return Results.Ok(TicketView.From(ticket));
});

app.MapPost("/assets", async (CreateAsset request, DeskDb db) =>
{
    if (string.IsNullOrWhiteSpace(request.AssetTag) || string.IsNullOrWhiteSpace(request.Name))
        return Results.BadRequest("Asset tag and name are required.");
    var asset = new Asset {
        AssetTag = request.AssetTag.Trim().ToUpperInvariant(),
        Name = request.Name.Trim(),
        SerialNumber = request.SerialNumber.Trim(),
        AssignedTo = request.AssignedTo?.Trim(),
        Status = AssetStatus.Available,
        PurchasedAt = request.PurchasedAt
    };
    db.Assets.Add(asset);
    try { await db.SaveChangesAsync(); }
    catch (DbUpdateException) { return Results.Conflict("Asset tag may already exist."); }
    return Results.Created($"/assets/{asset.Id}", asset);
});

app.MapGet("/assets", async (AssetStatus? status, DeskDb db) =>
{
    var query = db.Assets.AsNoTracking().AsQueryable();
    if (status.HasValue) query = query.Where(a => a.Status == status.Value);
    return Results.Ok(await query.OrderBy(a => a.AssetTag).ToListAsync());
});

app.MapPatch("/assets/{id:int}/assignment", async (int id, AssignAsset request, DeskDb db) =>
{
    var asset = await db.Assets.FindAsync(id);
    if (asset is null) return Results.NotFound();
    if (asset.Status == AssetStatus.Retired) return Results.Conflict("Retired assets cannot be assigned.");
    asset.AssignedTo = string.IsNullOrWhiteSpace(request.EmployeeEmail) ? null : request.EmployeeEmail.Trim().ToLowerInvariant();
    asset.Status = asset.AssignedTo is null ? AssetStatus.Available : AssetStatus.Assigned;
    await db.SaveChangesAsync();
    return Results.Ok(asset);
});

app.Run();

public enum TicketPriority { Low, Normal, High, Critical }
public enum TicketStatus { Open, InProgress, Resolved, Closed, Cancelled }
public enum AssetStatus { Available, Assigned, Repair, Retired }

public class Ticket
{
    public int Id { get; set; }
    public string Title { get; set; } = "";
    public string Description { get; set; } = "";
    public string ReporterEmail { get; set; } = "";
    public TicketPriority Priority { get; set; }
    public TicketStatus Status { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public DateTimeOffset UpdatedAt { get; set; }
    public DateTimeOffset DueAt { get; set; }
    public DateTimeOffset? ResolvedAt { get; set; }
    public List<TicketComment> Comments { get; set; } = [];
}

public class TicketComment
{
    public int Id { get; set; }
    public int TicketId { get; set; }
    public string Author { get; set; } = "";
    public string Body { get; set; } = "";
    public DateTimeOffset CreatedAt { get; set; }
}

public class Asset
{
    public int Id { get; set; }
    public string AssetTag { get; set; } = "";
    public string Name { get; set; } = "";
    public string SerialNumber { get; set; } = "";
    public string? AssignedTo { get; set; }
    public AssetStatus Status { get; set; }
    public DateOnly PurchasedAt { get; set; }
}

public class DeskDb(DbContextOptions<DeskDb> options) : DbContext(options)
{
    public DbSet<Ticket> Tickets => Set<Ticket>();
    public DbSet<TicketComment> TicketComments => Set<TicketComment>();
    public DbSet<Asset> Assets => Set<Asset>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Asset>().HasIndex(a => a.AssetTag).IsUnique();
        modelBuilder.Entity<Ticket>()
            .HasMany(t => t.Comments)
            .WithOne()
            .HasForeignKey(c => c.TicketId)
            .OnDelete(DeleteBehavior.Cascade);
    }
}

public record CreateTicket(string Title, string Description, string ReporterEmail, TicketPriority Priority);
public record AddComment(string Author, string Body);
public record ChangeTicketStatus(TicketStatus Status);
public record CreateAsset(string AssetTag, string Name, string SerialNumber, string? AssignedTo, DateOnly PurchasedAt);
public record AssignAsset(string? EmployeeEmail);
public record TicketView(int Id, string Title, string Description, string ReporterEmail,
    TicketPriority Priority, TicketStatus Status, DateTimeOffset CreatedAt, DateTimeOffset DueAt,
    DateTimeOffset? ResolvedAt)
{
    public static TicketView From(Ticket t) => new(
        t.Id, t.Title, t.Description, t.ReporterEmail, t.Priority,
        t.Status, t.CreatedAt, t.DueAt, t.ResolvedAt);
}
