import psycopg2
import os
from dotenv import load_dotenv

# .env ফাইল থেকে পাসওয়ার্ড ও তথ্যগুলো পড়ে নেওয়া
load_dotenv()

def setup_database():
    try:
        # ডেটাবেসের সাথে কানেক্ট করা
        connection = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            port=os.getenv("DB_PORT")
        )
        cursor = connection.cursor()

        # ১. টেবিল তৈরি করা
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_sales (
                transaction_id SERIAL PRIMARY KEY,
                date DATE NOT NULL,
                product_category VARCHAR(100),
                quantity_sold INT,
                unit_price DECIMAL(10, 2),
                total_revenue DECIMAL(10, 2)
            )
        """)

        # ২. ডেমো ডেটা যুক্ত করা (আগের ডেটা মুছে ফ্রেশ ডেটা ঢোকানো)
        cursor.execute("TRUNCATE TABLE daily_sales RESTART IDENTITY;")
        
        insert_query = """
            INSERT INTO daily_sales (date, product_category, quantity_sold, unit_price, total_revenue) 
            VALUES (%s, %s, %s, %s, %s)
        """
        
        # ফার্মাসিউটিক্যাল ও এগ্রো থিমের কিছু ডেমো ডেটা
        demo_data = [
            ('2026-06-01', 'Fertilizer', 50, 1200.00, 60000.00),
            ('2026-06-01', 'Poultry Feed', 100, 850.00, 85000.00),
            ('2026-06-02', 'Medicine', 200, 150.00, 30000.00),
            ('2026-06-02', 'Fertilizer', 30, 1200.00, 36000.00),
            ('2026-06-03', 'Dairy Products', 80, 500.00, 40000.00),
            ('2026-06-04', 'Medicine', 150, 150.00, 22500.00),
            ('2026-06-05', 'Poultry Feed', 120, 850.00, 102000.00)
        ]
        
        cursor.executemany(insert_query, demo_data)
        connection.commit()
        
        print("✅ ডেটাবেস সেটআপ এবং ডেমো ডেটা ইনসার্ট সফল হয়েছে!")

        cursor.close()
        connection.close()

    except Exception as error:
        print("❌ Error:", error)

# স্ক্রিপ্টটি রান করলে এই ফাংশনটি কল হবে
if __name__ == "__main__":
    setup_database()