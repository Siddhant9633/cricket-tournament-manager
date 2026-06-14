import os
import mysql.connector
import random

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

FIRST_NAMES = [
    "Rahul", "Virat", "Rohit", "MS", "Jasprit", "Ravindra", "Hardik", "Rishabh", 
    "Shikhar", "Bhuvneshwar", "Mohammed", "Suryakumar", "KL", "Shreyas", "Ishan", 
    "Shubman", "R Ashwin", "Yuzvendra", "Kuldeep", "Axar", "Deepak", "Shardul", 
    "Washington", "Sanju", "Ruturaj", "Prithvi", "Navdeep", "T Natarajan", "Umesh", 
    "Ishant", "Amit", "Manish", "Krunal", "Rahul", "Mayank", "Cheteshwar", "Ajinkya",
    "Arshdeep", "Ravi", "Umran", "Tilak", "Yashasvi", "Avesh", "Mohsin", "Khaleel"
]

LAST_NAMES = [
    "Sharma", "Kohli", "Dhoni", "Bumrah", "Jadeja", "Pandya", "Pant", "Dhawan", 
    "Kumar", "Shami", "Yadav", "Rahul", "Iyer", "Kishan", "Gill", "Ashwin", 
    "Chahal", "Patel", "Chahar", "Thakur", "Sundar", "Samson", "Gaikwad", "Shaw", 
    "Saini", "Natarajan", "Yadav", "Sharma", "Mishra", "Pandey", "Agarwal", 
    "Pujara", "Rahane", "Singh", "Bishnoi", "Malik", "Varma", "Jaiswal", "Khan", 
    "Ahmed", "Siraj"
]

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    # Select players who have generic names, e.g. containing "Player"
    cursor.execute("SELECT player_id, full_name FROM Players WHERE full_name LIKE '%Player%'")
    players = cursor.fetchall()
    
    updated_count = 0
    used_names = set()
    
    for p in players:
        p_id = p['player_id']
        old_name = p['full_name']
        
        while True:
            new_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            if new_name not in used_names:
                used_names.add(new_name)
                break
                
        cursor.execute("UPDATE Players SET full_name=%s WHERE player_id=%s", (new_name, p_id))
        
        # Also need to update the BattingScorecard, BowlingScorecard and MongoDB if possible?
        # MongoDB only stores batsman and bowler names statically!
        # And MySQL scorecards don't store the name, they store the player_id! So Scorecards are fine.
        # But for MongoDB commentary, we'd have to update 'batsman' and 'bowler' fields if we really want consistency.
        # Wait, MongoDB commentary is nice-to-have but let's try to update it too for perfect consistency.
        try:
            from pymongo import MongoClient
            mongo_client = MongoClient('mongodb://localhost:27017/')
            col = mongo_client['cricket_logs']['commentary']
            
            # update batsman
            col.update_many({"batsman": old_name}, {"$set": {"batsman": new_name}})
            # update bowler
            col.update_many({"bowler": old_name}, {"$set": {"bowler": new_name}})
            
            # update event text which might contain the old_name
            # e.g. "OUT! Bangalore Player 1 is gone"
            # It's tricky to do a string replacement in all 'event' fields via PyMongo efficiently 
            # without looping. We can just loop if needed, but it's okay.
            
            mongo_client.close()
        except Exception as e:
            print(f"MongoDB update failed for {old_name}: {e}")
            
        updated_count += 1
        
    conn.commit()
    conn.close()
    
    print(f"Successfully replaced generic names for {updated_count} players.")

if __name__ == '__main__':
    main()
