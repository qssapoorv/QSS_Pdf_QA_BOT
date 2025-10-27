import asyncio
import asyncpg
from asyncpg.exceptions import InvalidCatalogNameError

async def create_database():
    """Create qss_chatbot database if it doesn't exist"""

    # Connect to default postgres database
    try:
        conn = await asyncpg.connect(
            user='postgres',
            password='postgres',
            host='localhost',
            database='postgres'  # Connect to default database first
        )

        # Check if database exists
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = 'qss_chatbot'"
        )

        if exists:
            print("✓ Database 'qss_chatbot' already exists")
        else:
            # Create database
            await conn.execute('CREATE DATABASE qss_chatbot')
            print("✓ Database 'qss_chatbot' created successfully")

        await conn.close()

        # Test connection to new database
        test_conn = await asyncpg.connect(
            user='postgres',
            password='postgres',
            host='localhost',
            database='qss_chatbot'
        )
        print("✓ Successfully connected to qss_chatbot database")
        await test_conn.close()

    except Exception as e:
        print(f"✗ Error: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is running")
        print("2. Verify username/password: postgres/postgres")
        print("3. Check PostgreSQL is listening on localhost:5432")

if __name__ == "__main__":
    asyncio.run(create_database())
