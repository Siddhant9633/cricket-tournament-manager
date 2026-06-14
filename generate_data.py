import os
import mysql.connector
from pymongo import MongoClient
import random

# CONFIG
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def simulate_innings(team_id, opp_team_id, team_players, opp_players, match_id, innings, mongo_col, overs_to_play=5):
    # Setup stats
    batting_stats = {p['player_id']: {'runs':0, 'balls':0, 'fours':0, 'sixes':0, 'out':'Not Out'} for p in team_players}
    bowling_stats = {p['player_id']: {'overs':0.0, 'balls':0, 'runs':0, 'wickets':0, 'maidens':0} for p in opp_players}
    
    total_runs = 0
    total_wickets = 0
    
    batters = team_players.copy()
    bowlers = opp_players.copy()
    
    striker = batters.pop(0) if batters else None
    non_striker = batters.pop(0) if batters else None
    
    for over in range(1, overs_to_play + 1):
        if total_wickets == 10: break
        
        # Pick a bowler
        bowler = random.choice(bowlers)
        over_runs = 0
        
        for ball in range(1, 7):
            if total_wickets == 10: break
            
            # Outcome probabilities
            outcome = random.choices(
                ['0', '1', '2', '3', '4', '6', 'W'],
                weights=[30, 40, 10, 2, 10, 5, 5],
                k=1
            )[0]
            
            event_text = ""
            runs_this_ball = 0
            
            if outcome == 'W':
                batting_stats[striker['player_id']]['balls'] += 1
                batting_stats[striker['player_id']]['out'] = random.choice(['Bowled', 'Caught', 'LBW'])
                bowling_stats[bowler['player_id']]['balls'] += 1
                bowling_stats[bowler['player_id']]['wickets'] += 1
                total_wickets += 1
                event_text = f"OUT! {striker['full_name']} is gone ({batting_stats[striker['player_id']]['out']})."
                
                # Record to mongo
                mongo_col.insert_one({
                    'match_id': match_id,
                    'innings': innings,
                    'team_id': team_id,
                    'over': over,
                    'ball': ball,
                    'batsman': striker['full_name'],
                    'bowler': bowler['full_name'],
                    'event': event_text,
                    'runs': 0
                })
                
                # Next batsman
                striker = batters.pop(0) if batters else None
            else:
                runs = int(outcome)
                runs_this_ball = runs
                batting_stats[striker['player_id']]['balls'] += 1
                batting_stats[striker['player_id']]['runs'] += runs
                if runs == 4: batting_stats[striker['player_id']]['fours'] += 1
                if runs == 6: batting_stats[striker['player_id']]['sixes'] += 1
                
                bowling_stats[bowler['player_id']]['balls'] += 1
                bowling_stats[bowler['player_id']]['runs'] += runs
                over_runs += runs
                total_runs += runs
                
                if runs == 4: event_text = "FOUR! Brilliant shot."
                elif runs == 6: event_text = "SIX! Massive hit."
                elif runs == 0: event_text = "No run."
                else: event_text = f"{runs} run{'s' if runs>1 else ''} taken."
                
                # Record to mongo
                mongo_col.insert_one({
                    'match_id': match_id,
                    'innings': innings,
                    'team_id': team_id,
                    'over': over,
                    'ball': ball,
                    'batsman': striker['full_name'],
                    'bowler': bowler['full_name'],
                    'event': event_text,
                    'runs': runs
                })
                
                # Strike rotation
                if runs % 2 != 0 and striker and non_striker:
                    striker, non_striker = non_striker, striker
                    
        # End of over strike rotation
        if striker and non_striker:
            striker, non_striker = non_striker, striker
        
        if over_runs == 0:
            bowling_stats[bowler['player_id']]['maidens'] += 1
            
    # Calculate overs
    for p_id, st in bowling_stats.items():
        o = st['balls'] // 6
        b = st['balls'] % 6
        st['overs'] = float(f"{o}.{b}")
        
    return total_runs, batting_stats, bowling_stats


def main():
    print("Connecting to databases...")
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    mongo_client = MongoClient('mongodb://localhost:27017/')
    mongo_db = mongo_client['cricket_logs']
    commentary_col = mongo_db['commentary']

    print("Renumbering Match IDs (7-12 -> 1-6)...")
    try:
        cursor.execute("SET foreign_key_checks = 0;")
        
        cursor.execute("UPDATE Matches SET match_id = match_id - 6 WHERE match_id >= 7")
        cursor.execute("UPDATE BattingScorecard SET match_id = match_id - 6 WHERE match_id >= 7")
        cursor.execute("UPDATE BowlingScorecard SET match_id = match_id - 6 WHERE match_id >= 7")
        
        cursor.execute("SET foreign_key_checks = 1;")
        conn.commit()
        
        commentary_col.update_many({'match_id': {'$gte': 7}}, {'$inc': {'match_id': -6}})
        print("Renumbering complete!")
    except Exception as e:
        print(f"Error during renumbering: {e}")
        conn.rollback()

    print("Fetching Matches...")
    cursor.execute("SELECT * FROM Matches WHERE match_id BETWEEN 1 AND 5")
    matches = cursor.fetchall()
    
    for match in matches:
        m_id = match['match_id']
        t1_id = match['team1_id']
        t2_id = match['team2_id']
        
        print(f"Generating data for Match {m_id}...")
        
        # Clean existing data for this match
        cursor.execute("DELETE FROM BattingScorecard WHERE match_id=%s", (m_id,))
        cursor.execute("DELETE FROM BowlingScorecard WHERE match_id=%s", (m_id,))
        commentary_col.delete_many({'match_id': m_id})
        
        # Fetch players
        cursor.execute("SELECT * FROM Players WHERE team_id=%s", (t1_id,))
        t1_players = cursor.fetchall()
        
        cursor.execute("SELECT * FROM Players WHERE team_id=%s", (t2_id,))
        t2_players = cursor.fetchall()
        
        # Simulate Innings 1 (Team 1 batting)
        t1_runs, t1_bat_stats, t2_bowl_stats = simulate_innings(t1_id, t2_id, t1_players, t2_players, m_id, 1, commentary_col, overs_to_play=10)
        
        # Simulate Innings 2 (Team 2 batting)
        t2_runs, t2_bat_stats, t1_bowl_stats = simulate_innings(t2_id, t1_id, t2_players, t1_players, m_id, 2, commentary_col, overs_to_play=10)
        
        # Insert Batting Stats
        for p_id, st in t1_bat_stats.items():
            if st['balls'] > 0 or st['out'] != 'Not Out':
                cursor.execute("""
                    INSERT INTO BattingScorecard (match_id, player_id, team_id, runs_scored, balls_faced, fours, sixes, dismissal_type)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (m_id, p_id, t1_id, st['runs'], st['balls'], st['fours'], st['sixes'], st['out']))
        
        for p_id, st in t2_bat_stats.items():
            if st['balls'] > 0 or st['out'] != 'Not Out':
                cursor.execute("""
                    INSERT INTO BattingScorecard (match_id, player_id, team_id, runs_scored, balls_faced, fours, sixes, dismissal_type)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (m_id, p_id, t2_id, st['runs'], st['balls'], st['fours'], st['sixes'], st['out']))
                
        # Insert Bowling Stats
        for p_id, st in t2_bowl_stats.items():
            if st['balls'] > 0:
                cursor.execute("""
                    INSERT INTO BowlingScorecard (match_id, player_id, team_id, overs_bowled, runs_given, wickets, maidens)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (m_id, p_id, t2_id, st['overs'], st['runs'], st['wickets'], st['maidens']))
                
        for p_id, st in t1_bowl_stats.items():
            if st['balls'] > 0:
                cursor.execute("""
                    INSERT INTO BowlingScorecard (match_id, player_id, team_id, overs_bowled, runs_given, wickets, maidens)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (m_id, p_id, t1_id, st['overs'], st['runs'], st['wickets'], st['maidens']))
                
        # Determine Winner
        if t1_runs > t2_runs:
            margin = t1_runs - t2_runs
            cursor.execute("UPDATE Matches SET winner_id=%s, result_margin=%s WHERE match_id=%s", (t1_id, f"{margin} runs", m_id))
        elif t2_runs > t1_runs:
            margin = t2_runs - t1_runs
            cursor.execute("UPDATE Matches SET winner_id=%s, result_margin=%s WHERE match_id=%s", (t2_id, f"{margin} runs", m_id))
        else:
            cursor.execute("UPDATE Matches SET winner_id=NULL, result_margin='Tie' WHERE match_id=%s", (m_id,))
            
        conn.commit()
        print(f"Match {m_id} done! Team 1: {t1_runs}, Team 2: {t2_runs}")

    conn.close()
    mongo_client.close()
    print("All tasks completed successfully!")

if __name__ == '__main__':
    main()
