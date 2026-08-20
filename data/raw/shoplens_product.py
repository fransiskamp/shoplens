import random
import pandas as pd

# Kategori lintas sektor yang kaya dan lengkap
categories_data = {
    "Elektronik": {
        "sub": ["Keyboard", "Mouse", "Monitor", "Webcam", "External SSD", "Power Bank"],
        "brands": ["Logitech", "ASUS", "Lenovo", "SanDisk", "Anker", "Razer"],
        "materials": ["Plastic", "Aluminum", "Stainless Steel"],
    },
    "Smartphone": {
        "sub": ["Smartphone", "Tablet", "Smartwatch"],
        "brands": ["Samsung", "Apple", "Xiaomi", "OPPO", "vivo", "Realme"],
        "materials": ["Glass", "Aluminum", "Titanium"],
    },
    "Audio": {
        "sub": ["Wireless Headphone", "TWS Earbuds", "Bluetooth Speaker", "Soundbar"],
        "brands": ["Sony", "JBL", "Bose", "Jabra", "Marshall", "Philips"],
        "materials": ["Plastic", "Silicone", "Aluminum"],
    },
    "Fashion Pria": {
        "sub": ["T-Shirt", "Kemeja Oxford", "Polo Shirt", "Jeans Regular", "Chino Pants", "Jaket Denim"],
        "brands": ["Uniqlo", "H&M", "Erigo", "Levi's", "Wrangler", "Cotton On"],
        "materials": ["Cotton", "Denim", "Fleece", "Twill"],
    },
    "Fashion Wanita": {
        "sub": ["Blouse", "Midi Dress", "Rok Plisket", "Jeans High Waist", "Cardigan Rajut", "Outerwear"],
        "brands": ["Zara", "H&M", "Uniqlo", "Stradivarius", "This Is April", "Buttonscarves"],
        "materials": ["Cotton", "Polyester", "Chiffon", "Satin", "Linen"],
    },
    "Sepatu": {
        "sub": ["Sneakers Casual", "Running Shoes", "Slip-on", "Basketball Shoes"],
        "brands": ["Nike", "Adidas", "Puma", "New Balance", "Converse", "Vans", "Brodo", "Compass"],
        "materials": ["Leather", "Canvas", "Synthetic", "Mesh"],
    },
    "Rumah & Dapur": {
        "sub": ["Peralatan Masak Set", "Botol Minum Termos", "Lunch Box", "Air Fryer", "Blender Portable"],
        "brands": ["LocknLock", "Tefal", "Philips", "Sharp", "Miniso", "Ideal Life"],
        "materials": ["Stainless Steel", "Ceramic", "Glass", "Silicone"],
    },
    "Kecantikan & Skincare": {
        "sub": ["Facial Wash", "Brightening Serum", "Moisturizer Gel", "Sunscreen SPF 50", "Sheet Mask"],
        "brands": ["Wardah", "Skintific", "Somethinc", "Emina", "Avoskin", "The Originote", "Nivea"],
        "materials": ["Tidak Berlaku"],
    },
    "Furniture & Dekorasi": {
        "sub": ["Meja Kerja Minimalis", "Kursi Kantor Ergonomis", "Rak Buku Serbaguna", "Lampu Meja LED"],
        "brands": ["IKEA", "Miniso", "Olympic", "Dekoruma"],
        "materials": ["Wood", "Metal", "Particle Board", "Plastic"],
    },
    "Olahraga & Outdoor": {
        "sub": ["Matras Yoga", "Dumbbell Set", "Tas Ransel Outdoor", "Tenda Camping", "Botol Sepeda"],
        "brands": ["Eiger", "Consina", "Kettler", "Decathlon", "Speeds"],
        "materials": ["Nylon", "Rubber", "Canvas", "Iron"],
    }
}

products = []
cat_keys = list(categories_data.keys())

for i in range(1, 1001):
    cat_name = random.choice(cat_keys)
    cat_info = categories_data[cat_name]
    
    sub = random.choice(cat_info["sub"])
    brand = random.choice(cat_info["brands"])
    material = random.choice(cat_info["materials"])
    
    if "Wanita" in cat_name:
        gender = "Wanita"
    elif "Pria" in cat_name:
        gender = "Pria"
    elif cat_name in ["Sepatu", "Olahraga & Outdoor"]:
        gender = "Unisex"
    else:
        gender = "Tidak Berlaku"

    colors = ["Hitam", "Putih", "Navy", "Silver", "Abu-abu", "Cokelat", "Sage Green", "Rose Gold"]
    color = random.choice(colors)
    
    product_id = f"SL{str(i).zfill(6)}"
    product_name = f"{brand} {sub} {color} Ed. {i}"
    description = (
        f"Produk {sub} unggulan dari brand ternama {brand} dengan material pilihan {material}. "
        f"Menghadirkan performa, kenyamanan, serta desain estetis untuk menunjang aktivitas harian Anda."
    )
    
    if cat_name == "Smartphone":
        price = random.randint(2500000, 15000000)
    elif cat_name in ["Elektronik", "Audio", "Furniture & Dekorasi"]:
        price = random.randint(350000, 4500000)
    elif cat_name in ["Fashion Pria", "Fashion Wanita", "Sepatu", "Olahraga & Outdoor"]:
        price = random.randint(150000, 2200000)
    else:
        price = random.randint(45000, 400000)

    rating = round(random.uniform(4.2, 5.0), 1)
    review_count = random.randint(25, 4500)
    availability = random.choice(["Tersedia", "Stok Terbatas", "Tersedia"])

    products.append({
        "product_id": product_id,
        "product_name": product_name,
        "brand": brand,
        "gender": gender,
        "category": cat_name,
        "subcategory": sub,
        "description": description,
        "material": material,
        "color": color,
        "size": "One Size" if cat_name not in ["Fashion Pria", "Fashion Wanita"] else "M",
        "price": price,
        "rating": rating,
        "review_count": review_count,
        "availability": availability
    })

df = pd.DataFrame(products)
df.to_csv("shoplens_products.csv", index=False, encoding="utf-8-sig")
print("Dataset lengkap berhasil di-generate!")