import os
import mysql.connector
from pymongo import MongoClient
import random
import datetime

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD', ''),
    'database': 'cricket_tournament'
}

def simulate_innings(team_id, opp_team_id, team_players, opp_players, match_id, innings, mongo_col, overs_to_play=10):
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
            
            outcome = random.choices(
                ['0', '1', '2', '3', '4', '6', 'W'],
                weights=[30, 40, 10, 2, 10, 5, 5],
                k=1
            )[0]
            
            event_text = ""
            runs_this_ball = 0
            
            if outcome == 'W':
                batting_stats[striker['player_id']]['balls'] += 1
                batting_stats[striker['player_id']]['out'] = random.choice(['Bowled', 'Caught', 'LBW', 'Stumped'])
                bowling_stats[bowler['player_id']]['balls'] += 1
                bowling_stats[bowler['player_id']]['wickets'] += 1
                total_wickets += 1
                event_text = f"OUT! {striker['full_name']} is gone ({batting_stats[striker['player_id']]['out']})."
                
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
                
                if runs % 2 != 0 and striker and non_striker:
                    striker, non_striker = non_striker, striker
                    
        if striker and non_striker:
            striker, non_striker = non_striker, striker
        
        if over_runs == 0:
            bowling_stats[bowler['player_id']]['maidens'] += 1
            
    for p_id, st in bowling_stats.items():
        o = st['balls'] // 6
        b = st['balls'] % 6
        st['overs'] = float(f"{o}.{b}")
        
    return total_runs, batting_stats, bowling_stats

def main():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)
    
    mongo_client = MongoClient('mongodb://localhost:27017/')
    mongo_db = mongo_client['cricket_logs']
    commentary_col = mongo_db['commentary']

    # 1. Insert 4 new Teams
    new_teams = [
        ('Kolkata Knights', 'Kolkata', 'Brendon McCullum', 2008),
        ('Bangalore Challengers', 'Bangalore', 'Andy Flower', 2008),
        ('Rajasthan Royals', 'Jaipur', 'Kumar Sangakkara', 2008),
        ('Hyderabad Sunrisers', 'Hyderabad', 'Daniel Vettori', 2013)
    ]
    
    print("Inserting 4 new teams...")
    inserted_team_ids = []
    for t in new_teams:
        try:
            cursor.execute("INSERT INTO Teams (team_name, city, coach, founded_yr) VALUES (%s, %s, %s, %s)", t)
            team_id = cursor.lastrowid
            inserted_team_ids.append(team_id)
            cursor.execute("INSERT INTO PointsTable (team_id) VALUES (%s)", (team_id,))
            conn.commit()
            print(f"Added Team: {t[0]} (ID: {team_id})")
        except mysql.connector.Error as err:
            print(f"Error adding {t[0]}: {err}")
            # If already exists, fetch the team_id
            cursor.execute("SELECT team_id FROM Teams WHERE team_name=%s", (t[0],))
            res = cursor.fetchone()
            if res:
                inserted_team_ids.append(res['team_id'])

    # 2. Insert 11 players for each new team
    print("Inserting 44 players...")
    roles = ['Batsman', 'Batsman', 'Batsman', 'Batsman', 'Wicket-Keeper', 'All-Rounder', 'All-Rounder', 'Bowler', 'Bowler', 'Bowler', 'Bowler']
    
    for team_id in inserted_team_ids:
        cursor.execute("SELECT team_name FROM Teams WHERE team_id=%s", (team_id,))
        tname = cursor.fetchone()['team_name'].split()[0] # e.g. "Kolkata"
        
        # Check if players already exist for this team to avoid duplicates
        cursor.execute("SELECT count(*) as cnt FROM Players WHERE team_id=%s", (team_id,))
        if cursor.fetchone()['cnt'] > 0:
            print(f"Players already exist for Team ID {team_id}. Skipping player insertion.")
            continue
            
        for i in range(11):
            player_name = f"{tname} Player {i+1}"
            role = roles[i]
            jersey = random.randint(1, 99)
            is_cap = 1 if i == 0 else 0
            
            cursor.execute("INSERT INTO Players (team_id, full_name, role, jersey_no, is_captain) VALUES (%s, %s, %s, %s, %s)",
                           (team_id, player_name, role, jersey, is_cap))
        conn.commit()
        print(f"Added 11 players for Team ID {team_id}")

    # 3. Create 6 New Matches
    print("Creating 6 new matches...")
    # Get all team IDs and venue IDs
    cursor.execute("SELECT team_id FROM Teams")
    all_teams = [row['team_id'] for row in cursor.fetchall()]
    
    cursor.execute("SELECT venue_id FROM Venues")
    all_venues = [row['venue_id'] for row in cursor.fetchall()]
    
    new_match_ids = []
    base_date = datetime.date.today()
    
    for i in range(6):
        t1, t2 = random.sample(all_teams, 2)
        v = random.choice(all_venues)
        m_date = base_date + datetime.timedelta(days=i)
        
        cursor.execute("""
            INSERT INTO Matches (team1_id, team2_id, venue_id, match_date, match_type, status)
            VALUES (%s, %s, %s, %s, 'League', 'Completed')
        """, (t1, t2, v, m_date))
        m_id = cursor.lastrowid
        new_match_ids.append(m_id)
        conn.commit()
    
    print(f"Added 6 new matches: {new_match_ids}")

    # 4. Simulate the new matches
    for m_id in new_match_ids:
        print(f"Simulating Data for Match {m_id}...")
        
        cursor.execute("SELECT team1_id, team2_id FROM Matches WHERE match_id=%s", (m_id,))
        match = cursor.fetchone()
        t1_id = match['team1_id']
        t2_id = match['team2_id']
        
        # Fetch players
        cursor.execute("SELECT * FROM Players WHERE team_id=%s", (t1_id,))
        t1_players = cursor.fetchall()
        
        cursor.execute("SELECT * FROM Players WHERE team_id=%s", (t2_id,))
        t2_players = cursor.fetchall()
        
        # Ensure players exist
        if not t1_players or not t2_players:
            print(f"Skipping match {m_id} because one of the teams lacks players.")
            continue
            
        t1_runs, t1_bat_stats, t2_bowl_stats = simulate_innings(t1_id, t2_id, t1_players, t2_players, m_id, 1, commentary_col, overs_to_play=10)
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
