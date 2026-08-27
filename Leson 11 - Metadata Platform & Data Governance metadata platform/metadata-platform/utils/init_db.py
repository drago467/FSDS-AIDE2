import psycopg2
import numpy as np

# Database connection parameters
DB_CONFIG = {
    'user': 'postgres',
    'password': 'changeme',
    'host': 'localhost',
    'port': '5432'
}

def create_table(table_name, cols):
    """
    Creates the table if it does not exist.
    """
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        id SERIAL PRIMARY KEY,
        {', '.join([f"{col} DOUBLE PRECISION" for col in cols])}
    );
    """

    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(create_table_query)
            conn.commit()
    print(f"Table '{table_name}' ensured.")

def generate_random_data(table_name, cols, chunk_size, num_chunks):
    """
    Generates and inserts random data into the given table.

    Args:
        table_name (str): The name of the table to insert data into.
        cols (list): List of column names.
        chunk_size (int): Number of rows per chunk.
        num_chunks (int): Number of chunks to insert.
    """
    # Ensure the table exists
    create_table(table_name, cols)

    # Construct the SQL INSERT statement dynamically
    placeholders = ', '.join(['%s'] * len(cols))  # Generates (%s, %s, %s, %s)
    insert_query = f"""
    INSERT INTO {table_name} ({', '.join(cols)}) 
    VALUES ({placeholders})
    """

    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            for _ in range(num_chunks):
                # Generate a chunk of random data as a list of tuples
                data = [
                    tuple(float(value) for value in row)  # Convert np.float64 to Python float
                    for row in np.random.random_sample((chunk_size, len(cols)))
                ]

                # Execute the batch insert
                cur.executemany(insert_query, data)
                conn.commit()  # Commit after each chunk

    print(f"Inserted {chunk_size * num_chunks} random rows into {table_name}.")

def main():
    # Define the table and schema
    table_name = "sensor_data"
    cols = ["temperature", "velocity", "speed", "humidity"]

    # Generate and insert random data
    generate_random_data(table_name, cols, chunk_size=100, num_chunks=10)

if __name__ == "__main__":
    main()
