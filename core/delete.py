from models import Supplier
# Find and delete the bad supplier and its products
bad_supplier = Supplier.objects.filter(name='Mustek')
if bad_supplier.exists():
    count = bad_supplier.first().products.count()
    bad_supplier.delete()
    print(f"Deleted the '0' supplier and its {count} associated products.")
else:
    print("No '0' supplier found to delete.")