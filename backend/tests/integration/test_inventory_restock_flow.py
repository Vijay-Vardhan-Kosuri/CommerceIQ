from apps.inventory.models import InventoryMovement


def test_inventory_restock_creates_movement_ledger(auth_client, seeded_data):
    inv = seeded_data["inventories"][0]
    before = inv.quantity_on_hand
    res = auth_client.post(
        f"/api/v1/inventory/{inv.id}/adjust/",
        {"quantity_delta": 15, "movement_type": "restock", "reference": "PO-55"},
        format="json",
    )
    assert res.status_code == 200
    assert res.data["quantity_on_hand"] == before + 15
    assert InventoryMovement.objects.filter(inventory=inv, reference="PO-55").exists()
