// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Test.sol";
import "../src/SupplyChainProvenance.sol";

contract SupplyChainProvenanceTest is Test {
    SupplyChainProvenance private registry;
    address private manufacturer = address(0xA11CE);
    address private carrier = address(0xB0B);
    address private recipient = address(0xCAFE);

    function setUp() public {
        registry = new SupplyChainProvenance();
        registry.setActor(manufacturer, true);
        registry.setActor(carrier, true);
        registry.setActor(recipient, true);
    }

    function testRegistersBatchAndTracksCheckpoint() public {
        vm.prank(manufacturer);
        uint256 id = registry.registerBatch("COFFEE-LOT-42", 500, keccak256("origin-doc"));

        vm.prank(manufacturer);
        registry.addCheckpoint(id, keccak256("quality-inspection"));

        SupplyChainProvenance.Batch memory batch = registry.getBatch(id);
        assertEq(batch.productCode, "COFFEE-LOT-42");
        assertEq(batch.quantity, 500);
        assertEq(batch.checkpointCount, 2);
        assertEq(batch.currentCustodian, manufacturer);
    }

    function testHandoverAndDeliveryLifecycle() public {
        vm.prank(manufacturer);
        uint256 id = registry.registerBatch("TEA-LOT-7", 80, keccak256("origin"));

        vm.prank(manufacturer);
        registry.handover(id, carrier);
        assertEq(uint256(registry.getBatch(id).state), uint256(SupplyChainProvenance.BatchState.InTransit));

        vm.prank(carrier);
        registry.handover(id, recipient);

        vm.prank(recipient);
        registry.confirmDelivery(id);

        assertEq(uint256(registry.getBatch(id).state), uint256(SupplyChainProvenance.BatchState.Delivered));
    }

    function testUnauthorizedActorCannotRegister() public {
        address stranger = address(0xBAD);
        vm.prank(stranger);
        vm.expectRevert("actor not authorized");
        registry.registerBatch("X", 1, keccak256("meta"));
    }

    function testOnlyCurrentCustodianCanHandover() public {
        vm.prank(manufacturer);
        uint256 id = registry.registerBatch("PART-1", 4, keccak256("meta"));

        vm.prank(carrier);
        vm.expectRevert("current custodian only");
        registry.handover(id, recipient);
    }

    function testDisputeMustBeResolvedByOwner() public {
        vm.prank(manufacturer);
        uint256 id = registry.registerBatch("LOT-9", 10, keccak256("meta"));

        vm.prank(manufacturer);
        registry.raiseDispute(id, keccak256("evidence"));

        vm.prank(manufacturer);
        vm.expectRevert("owner only");
        registry.resolveDispute(id, SupplyChainProvenance.BatchState.Registered);

        registry.resolveDispute(id, SupplyChainProvenance.BatchState.Registered);
        assertEq(uint256(registry.getBatch(id).state), uint256(SupplyChainProvenance.BatchState.Registered));
    }
}
