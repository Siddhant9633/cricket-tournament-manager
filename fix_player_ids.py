import os
import mysql.connector

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Disable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS=0;")
        
        # Get all players ordered by their current ID
        cursor.execute("SELECT player_id FROM Players ORDER BY player_id ASC")
        players = cursor.fetchall()
        
        new_id = 1
        for p in players:
            old_id = p['player_id']
            
            # If the old_id is already the new_id, skip to save updates
            if old_id == new_id:
                new_id += 1
                continue
                
            # Temporarily update to a negative ID to avoid unique constraint collisions
            # if we were shifting them up, but since we are shifting down (17 to 1), 
            # it shouldn't collide as long as 1 to 16 are free. 
            # But just to be safe, we can use a temp negative ID or just directly set it
            # since we know 1-16 are free.
            
            # Update BattingScorecard
            cursor.execute("UPDATE BattingScorecard SET player_id = %s WHERE player_id = %s", (new_id, old_id))
            
            # Update BowlingScorecard
            cursor.execute("UPDATE BowlingScorecard SET player_id = %s WHERE player_id = %s", (new_id, old_id))
            
            # Update Players
            cursor.execute("UPDATE Players SET player_id = %s WHERE player_id = %s", (new_id, old_id))
            
            new_id += 1
            
        # Reset the AUTO_INCREMENT value for future inserts
        cursor.execute(f"ALTER TABLE Players AUTO_INCREMENT = {new_id};")
        
        # Re-enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS=1;")
        
        conn.commit()
        print(f"Successfully renumbered player IDs. Next auto-increment will be {new_id}.")
        
    except Exception as e:
        conn.rollback()
        # Ensure foreign key checks are re-enabled even on failure
        cursor.execute("SET FOREIGN_KEY_CHECKS=1;")
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    main()
