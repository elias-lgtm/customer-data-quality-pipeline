// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title SupplyChainProvenance
/// @notice Records custody transfers and tamper-evident checkpoint hashes for product batches.
/// @dev This is a portfolio contract, not a certified logistics or compliance system.
contract SupplyChainProvenance {
    enum BatchState {
        Registered,
        InTransit,
        Delivered,
        Disputed
    }

    struct Batch {
        uint256 id;
        string productCode;
        uint256 quantity;
        address currentCustodian;
        BatchState state;
        bytes32 metadataHash;
        bytes32 lastCheckpointHash;
        uint64 checkpointCount;
        uint64 createdAt;
        uint64 updatedAt;
    }

    address public immutable owner;
    uint256 public nextBatchId = 1;

    mapping(address => bool) public authorizedActors;
    mapping(uint256 => Batch) private batches;

    event ActorAuthorizationChanged(address indexed actor, bool authorized);
    event BatchRegistered(
        uint256 indexed batchId,
        string productCode,
        uint256 quantity,
        address indexed manufacturer,
        bytes32 metadataHash
    );
    event CheckpointAdded(
        uint256 indexed batchId,
        address indexed actor,
        bytes32 checkpointHash,
        uint64 checkpointNumber,
        uint64 timestamp
    );
    event CustodyTransferred(
        uint256 indexed batchId,
        address indexed from,
        address indexed to,
        uint64 timestamp
    );
    event BatchDelivered(uint256 indexed batchId, address indexed recipient, uint64 timestamp);
    event DisputeRaised(uint256 indexed batchId, address indexed reporter, bytes32 evidenceHash);
    event DisputeResolved(uint256 indexed batchId, BatchState restoredState);

    modifier onlyOwner() {
        require(msg.sender == owner, "owner only");
        _;
    }

    modifier onlyActor() {
        require(authorizedActors[msg.sender], "actor not authorized");
        _;
    }

    constructor() {
        owner = msg.sender;
        authorizedActors[msg.sender] = true;
        emit ActorAuthorizationChanged(msg.sender, true);
    }

    function setActor(address actor, bool authorized) external onlyOwner {
        require(actor != address(0), "zero actor");
        authorizedActors[actor] = authorized;
        emit ActorAuthorizationChanged(actor, authorized);
    }

    function registerBatch(
        string calldata productCode,
        uint256 quantity,
        bytes32 metadataHash
    ) external onlyActor returns (uint256 batchId) {
        require(bytes(productCode).length > 0, "product code required");
        require(quantity > 0, "quantity must be positive");
        require(metadataHash != bytes32(0), "metadata hash required");

        batchId = nextBatchId++;
        uint64 nowTime = uint64(block.timestamp);

        batches[batchId] = Batch({
            id: batchId,
            productCode: productCode,
            quantity: quantity,
            currentCustodian: msg.sender,
            state: BatchState.Registered,
            metadataHash: metadataHash,
            lastCheckpointHash: metadataHash,
            checkpointCount: 1,
            createdAt: nowTime,
            updatedAt: nowTime
        });

        emit BatchRegistered(batchId, productCode, quantity, msg.sender, metadataHash);
        emit CheckpointAdded(batchId, msg.sender, metadataHash, 1, nowTime);
    }

    function addCheckpoint(uint256 batchId, bytes32 checkpointHash)
        external
        onlyActor
    {
        Batch storage batch = batches[batchId];
        require(batch.id != 0, "batch not found");
        require(batch.currentCustodian == msg.sender, "current custodian only");
        require(
            batch.state == BatchState.Registered || batch.state == BatchState.InTransit,
            "batch not active"
        );
        require(checkpointHash != bytes32(0), "checkpoint hash required");

        batch.lastCheckpointHash = checkpointHash;
        batch.checkpointCount += 1;
        batch.updatedAt = uint64(block.timestamp);

        emit CheckpointAdded(
            batchId,
            msg.sender,
            checkpointHash,
            batch.checkpointCount,
            batch.updatedAt
        );
    }

    function handover(uint256 batchId, address nextCustodian)
        external
        onlyActor
    {
        Batch storage batch = batches[batchId];
        require(batch.id != 0, "batch not found");
        require(batch.currentCustodian == msg.sender, "current custodian only");
        require(batch.state == BatchState.Registered || batch.state == BatchState.InTransit, "batch not transferable");
        require(nextCustodian != address(0) && nextCustodian != msg.sender, "invalid recipient");
        require(authorizedActors[nextCustodian], "recipient not authorized");

        address previous = batch.currentCustodian;
        batch.currentCustodian = nextCustodian;
        batch.state = BatchState.InTransit;
        batch.updatedAt = uint64(block.timestamp);

        emit CustodyTransferred(batchId, previous, nextCustodian, batch.updatedAt);
    }

    function confirmDelivery(uint256 batchId) external onlyActor {
        Batch storage batch = batches[batchId];
        require(batch.id != 0, "batch not found");
        require(batch.currentCustodian == msg.sender, "current custodian only");
        require(batch.state == BatchState.InTransit, "batch not in transit");

        batch.state = BatchState.Delivered;
        batch.updatedAt = uint64(block.timestamp);
        emit BatchDelivered(batchId, msg.sender, batch.updatedAt);
    }

    function raiseDispute(uint256 batchId, bytes32 evidenceHash) external onlyActor {
        Batch storage batch = batches[batchId];
        require(batch.id != 0, "batch not found");
        require(
            msg.sender == batch.currentCustodian || msg.sender == owner,
            "custodian or owner only"
        );
        require(batch.state != BatchState.Delivered && batch.state != BatchState.Disputed, "cannot dispute");
        require(evidenceHash != bytes32(0), "evidence hash required");

        batch.state = BatchState.Disputed;
        batch.lastCheckpointHash = evidenceHash;
        batch.updatedAt = uint64(block.timestamp);
        emit DisputeRaised(batchId, msg.sender, evidenceHash);
    }

    function resolveDispute(uint256 batchId, BatchState restoredState) external onlyOwner {
        Batch storage batch = batches[batchId];
        require(batch.id != 0, "batch not found");
        require(batch.state == BatchState.Disputed, "batch not disputed");
        require(
            restoredState == BatchState.Registered || restoredState == BatchState.InTransit,
            "invalid restored state"
        );

        batch.state = restoredState;
        batch.updatedAt = uint64(block.timestamp);
        emit DisputeResolved(batchId, restoredState);
    }

    function getBatch(uint256 batchId) external view returns (Batch memory) {
        Batch memory batch = batches[batchId];
        require(batch.id != 0, "batch not found");
        return batch;
    }
}
