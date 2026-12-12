-- Sample data so the demo has teams, positions, and players to show

INSERT INTO teams (name, league, stadium) VALUES
    ('Chelsea', 'Premier League', 'Stamford Bridge'),
    ('Arsenal', 'Premier League', 'Emirates Stadium'),
    ('Liverpool', 'Premier League', 'Anfield'),
    ('Barcelona', 'La Liga', 'Spotify Camp Nou');

INSERT INTO positions (position_name) VALUES
    ('Goalkeeper'),
    ('Defender'),
    ('Midfielder'),
    ('Forward');

-- Mixed ages and ratings so range filters are easy to demo
INSERT INTO players (team_id, position_id, name, nationality, age, scout_rating) VALUES
    (1, 4, 'Cole Palmer', 'England', 22, 8.6),
    (1, 3, 'Moises Caicedo', 'Ecuador', 22, 8.1),
    (1, 2, 'Levi Colwill', 'England', 21, 7.4),
    (1, 1, 'Robert Sanchez', 'Spain', 26, 6.8),
    (2, 4, 'Bukayo Saka', 'England', 22, 8.9),
    (2, 3, 'Declan Rice', 'England', 25, 8.5),
    (2, 2, 'William Saliba', 'France', 23, 8.4),
    (3, 4, 'Mohamed Salah', 'Egypt', 32, 9.1),
    (3, 3, 'Alexis Mac Allister', 'Argentina', 25, 8.0),
    (3, 2, 'Virgil van Dijk', 'Netherlands', 33, 8.7),
    (4, 4, 'Lamine Yamal', 'Spain', 17, 8.8),
    (4, 3, 'Pedri', 'Spain', 21, 8.3),
    (4, 1, 'Marc-Andre ter Stegen', 'Germany', 32, 7.6);

INSERT INTO matches (home_team_id, away_team_id, match_date, referee) VALUES
    (1, 2, '2026-02-14', 'Michael Oliver'),
    (3, 4, '2026-03-01', 'Anthony Taylor');

INSERT INTO match_events (match_id, player_id, event_type, minute) VALUES
    (1, 1, 'Goal', 18),
    (1, 5, 'Goal', 67),
    (1, 6, 'Yellow Card', 74),
    (2, 8, 'Goal', 12),
    (2, 11, 'Assist', 12);

INSERT INTO player_match_stats (match_id, player_id, goals, assists, tackles, rating) VALUES
    (1, 1, 1, 0, 2, 8.4),
    (1, 5, 1, 0, 1, 8.2),
    (2, 8, 1, 0, 0, 8.7),
    (2, 11, 0, 1, 1, 7.9);
