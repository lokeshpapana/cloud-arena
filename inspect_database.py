#!/usr/bin/env python3
"""
Database Inspection Script
Verifies existing experimental data in cloudarena.db
"""

import sqlite3
import sys
from pathlib import Path

def inspect_database():
    db_path = Path("data/cloudarena.db")
    
    if not db_path.exists():
        print("❌ Database file not found at data/cloudarena.db")
        return
    
    print(f"✅ Database file exists: {db_path}")
    print(f"   Size: {db_path.stat().st_size:,} bytes\n")
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Get all tables
        print("=" * 70)
        print("DATABASE TABLES")
        print("=" * 70)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found in database.\n")
            conn.close()
            return
        
        for (table_name,) in tables:
            print(f"\n📋 Table: {table_name}")
            
            # Get schema
            cursor.execute(f"PRAGMA table_info({table_name})")
            schema = cursor.fetchall()
            print("\n   Schema:")
            for col in schema:
                col_id, name, dtype, notnull, default, pk = col
                pk_marker = " [PRIMARY KEY]" if pk else ""
                notnull_marker = " NOT NULL" if notnull else ""
                print(f"     - {name}: {dtype}{notnull_marker}{pk_marker}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n   Row count: {count:,}")
            
            if count > 0 and table_name == "benchmark_runs":
                print("\n   Sample Records (first 3):")
                cursor.execute(f"""
                    SELECT run_id, timestamp, technique, input_name, 
                           original_size, encoded_size, compression_ratio,
                           total_time_ms, saving_percentage, verified
                    FROM {table_name} 
                    ORDER BY timestamp DESC 
                    LIMIT 3
                """)
                samples = cursor.fetchall()
                
                for i, row in enumerate(samples, 1):
                    print(f"\n   Record {i}:")
                    print(f"     Run ID: {row[0][:16]}...")
                    print(f"     Timestamp: {row[1]}")
                    print(f"     Technique: {row[2]}")
                    print(f"     Input: {row[3]}")
                    print(f"     Original Size: {row[4]:,} bytes")
                    print(f"     Encoded Size: {row[5]:,} bytes")
                    print(f"     Compression Ratio: {row[6]}x")
                    print(f"     Total Time: {row[7]} ms")
                    print(f"     Saving %: {row[8]}%")
                    print(f"     Verified: {bool(row[9])}")
                
                # Get summary statistics
                print("\n   Summary Statistics:")
                cursor.execute(f"""
                    SELECT 
                        technique,
                        COUNT(*) as count,
                        AVG(compression_ratio) as avg_ratio,
                        AVG(saving_percentage) as avg_saving
                    FROM {table_name}
                    GROUP BY technique
                    ORDER BY count DESC
                """)
                stats = cursor.fetchall()
                
                print(f"\n   {'Technique':<30} {'Count':<10} {'Avg Ratio':<12} {'Avg Saving %':<15}")
                print(f"   {'-'*67}")
                for stat in stats:
                    print(f"   {stat[0]:<30} {stat[1]:<10} {stat[2]:<12.2f} {stat[3]:<15.2f}")
        
        conn.close()
        print("\n" + "=" * 70)
        print("DATABASE INSPECTION COMPLETE")
        print("=" * 70)
        
    except sqlite3.Error as e:
        print(f"❌ SQLite error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    inspect_database()
