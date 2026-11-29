import streamlit as st
import pandas as pd
import os
import plotly.graph_objects as go

# -------------------------
# Drivers and Races
# -------------------------
DRIVERS = [
    "Lando Norris", "Oscar Piastri", "George Russell", "Kimi Antonelli",
    "Max Verstappen", "Isack Hadjar", "Charles Leclerc", "Lewis Hamilton",
    "Carlos Sainz Jr.", "Alexander Albon", "Liam Lawson", "Arvid Lindblad",
    "Fernando Alonso", "Lance Stroll", "Esteban Ocon", "Oliver Bearman",
    "Nico Hülkenberg", "Gabriel Bortoleto", "Pierre Gasly", "Franco Colapinto",
    "Valtteri Bottas", "Sergio Pérez",

    # Reserve/substitute drivers
    "Yuki Tsunoda", "Ryo Hirakawa", "Rafael Câmara"
]

# Format: "Simple Name | Official Name"
RACES = {
    "Australian GP | Formula 1 Qatar Airways Australian Grand Prix": "",
    "Chinese GP | Formula 1 Heineken Chinese Grand Prix": "",
    "Japanese GP | Formula 1 Aramco Japanese Grand Prix": "",
    "Bahrain GP | Formula 1 Gulf Air Bahrain Grand Prix": "",
    "Saudi Arabian GP | Formula 1 STC Saudi Arabian Grand Prix": "",
    "Miami GP | Formula 1 Crypto.com Miami Grand Prix": "",
    "Canadian GP | Formula 1 Lenovo Grand Prix du Canada": "",
    "Monaco GP | Formula 1 Louis Vuitton Grand Prix de Monaco": "",
    "Barcelona GP | Formula 1 MSC Cruises Gran Premio de Barcelona-Catalunya": "",
    "Austrian GP | Formula 1 Lenovo Austrian Grand Prix": "",
    "British GP | Formula 1 Pirelli British Grand Prix": "",
    "Belgian GP | Formula 1 Rolex Belgian Grand Prix": "",
    "Hungarian GP | Formula 1 AWS Hungarian Grand Prix": "",
    "Dutch GP | Formula 1 Heineken Dutch Grand Prix": "",
    "Italian GP | Formula 1 Pirelli Gran Premio d’Italia": "",
    "Spanish GP | Formula 1 TAG Heuer Spanish Grand Prix (Madrid)": "",
    "Azerbaijan GP | Formula 1 Qatar Airways Azerbaijan Grand Prix": "",
    "Bahrain GP | Formula 1 Guld Air Bahrain Grand Prix in Malaysia": "",
    "Singapore GP | Formula 1 Singapore Airlines Singapore Grand Prix": "",
    "United States GP | Formula 1 MSC Cruises United States Grand Prix": "",
    "Mexico City GP | Formula 1 Gran Premio de la Ciudad de México": "",
    "São Paulo GP | Formula 1 MSC Cruises Grande Prêmio de São Paulo": "",
    "Las Vegas GP | Formula 1 Heineken Las Vegas Grand Prix": "",
    "Qatar GP | Formula 1 Qatar Airways Qatar Grand Prix": "",
    "Abu Dhabi GP | Formula 1 Etihad Airways Abu Dhabi Grand Prix": ""
}

SPRINT_RACES = [
    "Chinese GP | Formula 1 Heineken Chinese Grand Prix",
    "Miami GP | Formula 1 Crypto.com Miami Grand Prix",
    "Canadian GP | Formula 1 Lenovo Grand Prix du Canada",
    "British GP | Formula 1 Pirelli British Grand Prix",
    "Dutch GP | Formula 1 Heineken Dutch Grand Prix",
    "Singapore GP | Formula 1 Singapore Airlines Singapore Grand Prix"
]

PLAYERS = ["Player 1", "Player 2", "Player 3", "Player 4"]

# -------------------------
# CSV Filenames
# -------------------------
PREDICTIONS_FILE = "predictions.csv"
RESULTS_FILE = "results.csv"
SEASON_TOTALS_FILE = "season_totals.csv"
RACE_SCORES_FILE = "race_scores.csv"
SPRINT_RESULTS_FILE = "sprint_results.csv"
MANUAL_POINTS_FILE = "manual_points.csv"

# -------------------------
# F1 official points
# -------------------------
F1_POINTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]

SPRINT_POINTS_SYSTEM = [8, 7, 6, 5, 4, 3, 2, 1]

# -------------------------
# Team Colors System (NEW)
# -------------------------
DRIVER_TEAMS = {
    "Lando Norris": "McLaren", "Oscar Piastri": "McLaren",
    "George Russell": "Mercedes", "Kimi Antonelli": "Mercedes",
    "Charles Leclerc": "Ferrari", "Lewis Hamilton": "Ferrari",
    "Max Verstappen": "Red Bull", "Isack Hadjar": "Red Bull",
    "Fernando Alonso": "Aston Martin", "Lance Stroll": "Aston Martin",
    "Pierre Gasly": "Alpine", "Franco Colapinto": "Alpine",
    "Esteban Ocon": "Haas", "Oliver Bearman": "Haas",
    "Carlos Sainz Jr.": "Williams", "Alexander Albon": "Williams",
    "Liam Lawson": "Racing Bulls", "Arvid Lindblad": "Racing Bulls",
    "Nico Hülkenberg": "Audi", "Gabriel Bortoleto": "Audi",
    "Valtteri Bottas": "Cadillac", "Sergio Pérez": "Cadillac",
    "Yuki Tsunoda": "Racing Bulls",
}

TEAM_COLORS = {
    "McLaren": "#FF8000",
    "Mercedes": "#00D2BE",
    "Ferrari": "#DC0000",
    "Red Bull": "#1E41FF",
    "Aston Martin": "#006F62",
    "Alpine": "#0090FF",
    "Haas": "#B6B6B6",
    "Williams": "#005AFF",
    "Racing Bulls": "#2B5FFF",
    "Audi": "#C00000",
    "Kick Sauber": "#777777",
}

# -------------------------
# Race Driver Substitutions
# -------------------------
#
# These changes ONLY apply to the specified race.
#
# Types:
#   "out"       = driver does not participate
#   "transfer"  = driver moves to another team for this race
#   "in"        = reserve driver enters the race
#
# Example:
#
# Hadjar is out of the Dutch GP.
# Lawson transfers Racing Bulls -> Red Bull.
# Tsunoda enters Racing Bulls.
#

RESERVE_DRIVERS = {
    "Yuki Tsunoda",
}

RACE_DRIVER_OVERRIDES = {
    "Dutch GP | Formula 1 Heineken Dutch Grand Prix": [
        {"driver": "Isack Hadjar", "type": "out"},
        {
            "driver": "Liam Lawson",
            "type": "transfer",
            "from_team": "Racing Bulls",
            "to_team": "Red Bull"
        },
        {
            "driver": "Yuki Tsunoda",
            "type": "in",
            "team": "Racing Bulls"
        },
    ],

    "Italian GP | Formula 1 Pirelli Gran Premio d’Italia": [
        {"driver": "Isack Hadjar", "type": "out"},
        {
            "driver": "Liam Lawson",
            "type": "transfer",
            "from_team": "Racing Bulls",
            "to_team": "Red Bull"
        },
        {
            "driver": "Yuki Tsunoda",
            "type": "in",
            "team": "Racing Bulls"
        },
    ],

    "Spanish GP | Formula 1 TAG Heuer Spanish Grand Prix (Madrid)": [
        {"driver": "Isack Hadjar", "type": "out"},
        {
            "driver": "Liam Lawson",
            "type": "transfer",
            "from_team": "Racing Bulls",
            "to_team": "Red Bull"
        },
        {
            "driver": "Yuki Tsunoda",
            "type": "in",
            "team": "Racing Bulls"
        },
    ],

    "Mexico City GP | Formula 1 Gran Premio de la Ciudad de México": [
        {"driver": "Esteban Ocon", "type": "out"},
        {
            "driver": "Ryo Hirakawa",
            "type": "in",
            "team": "Haas"
        },
    ],

    "São Paulo GP | Formula 1 MSC Cruises Grande Prêmio de São Paulo": [
        {"driver": "Esteban Ocon", "type": "out"},
        {
            "driver": "Rafael Câmara",
            "type": "in",
            "team": "Haas"
        },
    ],

    "Las Vegas GP | Formula 1 Heineken Las Vegas Grand Prix": [
        {"driver": "Esteban Ocon", "type": "out"},
        {
            "driver": "Rafael Câmara",
            "type": "in",
            "team": "Haas"
        },
    ],

    "Qatar GP | Formula 1 Qatar Airways Qatar Grand Prix": [
        {"driver": "Esteban Ocon", "type": "out"},
        {
            "driver": "Rafael Câmara",
            "type": "in",
            "team": "Haas"
        },
    ],

    "Abu Dhabi GP | Formula 1 Etihad Airways Abu Dhabi Grand Prix": [
        {"driver": "Esteban Ocon", "type": "out"},
        {
            "driver": "Rafael Câmara",
            "type": "in",
            "team": "Haas"
        },
    ],
}


def get_race_drivers(race):
    # Start with the normal full-time drivers,
    # excluding reserve drivers
    active_drivers = set(DRIVERS) - RESERVE_DRIVERS

    overrides = RACE_DRIVER_OVERRIDES.get(race, [])

    # Remove drivers who are out
    for change in overrides:
        if change["type"] == "out":
            active_drivers.discard(change["driver"])

    # Add substitute drivers
    for change in overrides:
        if change["type"] == "in":
            active_drivers.add(change["driver"])

    return list(active_drivers)


def get_race_driver_teams(race):
    """
    Returns the team each driver is driving for
    during this specific race.
    """

    teams = DRIVER_TEAMS.copy()

    overrides = RACE_DRIVER_OVERRIDES.get(race, [])

    for change in overrides:

        if change["type"] == "transfer":
            teams[change["driver"]] = change["to_team"]

        elif change["type"] == "in":
            teams[change["driver"]] = change["team"]

    return teams

def get_driver_color_at_race(driver, race_index, races_done):
    """
    Returns the driver's team color based on the most recent
    race they actually drove in.
    """

    # Default to their normal team
    current_team = DRIVER_TEAMS.get(driver, "Unknown")

    # Look through completed races up to this point
    for race in races_done[:race_index + 1]:
        overrides = RACE_DRIVER_OVERRIDES.get(race, [])

        # Check whether this driver transferred teams
        for change in overrides:
            if change["driver"] == driver:
                if change["type"] == "transfer":
                    current_team = change["to_team"]
                elif change["type"] == "in":
                    current_team = change["team"]

    return TEAM_COLORS.get(current_team, "#999999")

def get_championship_totals():
    """
    Calculates the actual Drivers' Championship.

    This is completely separate from the prediction
    leaderboard.

    Any driver who scores F1 points gets those points,
    including reserve/substitute drivers.
    """

    driver_totals = {
        driver: 0
        for driver in DRIVERS
    }

    # --------------------------------
    # Grand Prix points
    # --------------------------------

    for race, results in st.session_state.results.items():

        for pos, driver in enumerate(results):

            if not driver:
                continue

            # Safety: allow a driver to score even if
            # they were added later.
            if driver not in driver_totals:
                driver_totals[driver] = 0

            if pos < len(F1_POINTS):
                driver_totals[driver] += F1_POINTS[pos]

    # --------------------------------
    # Sprint points
    # --------------------------------

    for race, results in st.session_state.sprint_results.items():

        for pos, driver in enumerate(results):

            if not driver:
                continue

            if driver not in driver_totals:
                driver_totals[driver] = 0

            if pos < len(SPRINT_POINTS_SYSTEM):
                driver_totals[driver] += SPRINT_POINTS_SYSTEM[pos]

    return driver_totals


def get_championship_order():
    """
    Returns all drivers ordered by their actual
    Drivers' Championship points.
    """

    driver_totals = get_championship_totals()

    return sorted(
        driver_totals.keys(),
        key=lambda driver: driver_totals[driver],
        reverse=True
    )


def get_race_driver_order(race):
    """
    Returns ONLY the drivers who are competing in this race,
    ordered by their current Drivers' Championship position.

    This is what the prediction/result dropdowns should use.
    """

    active_drivers = get_race_drivers(race)

    championship_order = get_championship_order()

    ordered = [
        driver
        for driver in championship_order
        if driver in active_drivers
    ]

    return ordered

def adjust_color(hex_color, factor=1.0):
    hex_color = hex_color.lstrip('#')
    rgb = [int(hex_color[i:i+2], 16) for i in (0, 2, 4)]
    rgb = [max(0, min(255, int(c * factor))) for c in rgb]
    return '#%02x%02x%02x' % tuple(rgb)

def get_driver_color(driver):
    team = DRIVER_TEAMS.get(driver, "Unknown")
    base = TEAM_COLORS.get(team, "#999999")

    # slight variation between teammates (optional feature)
    # deterministic using name hash
    variation = 0.85 if hash(driver) % 2 == 0 else 1.0

    return adjust_color(base, variation)

# -------------------------
# Helper functions to load CSVs
# -------------------------
def load_predictions():
    if os.path.exists(PREDICTIONS_FILE):
        df = pd.read_csv(PREDICTIONS_FILE)
        data = {}
        for race in df["Race"].unique():
            data[race] = {}
            race_df = df[df["Race"] == race]
            for player in PLAYERS:
                player_row = race_df[race_df["Player"] == player]
                if not player_row.empty:
                    data[race][player] = [player_row[f"P{i+1}"].values[0] if pd.notna(player_row[f"P{i+1}"].values[0]) else "" for i in range(22)]
                else:
                    data[race][player] = [""]*22
        return data
    else:
        return {race: {p: [""]*22 for p in PLAYERS} for race in RACES}

def load_results():
    if os.path.exists(RESULTS_FILE):
        df = pd.read_csv(RESULTS_FILE)
        data = {}
        for race in df["Race"].unique():
            row = df[df["Race"] == race].iloc[0]
            data[race] = [row[f"P{i+1}"] if pd.notna(row[f"P{i+1}"]) else "" for i in range(22)]
        return data
    else:
        return {race: [""]*22 for race in RACES}

def load_season_totals():
    if os.path.exists(SEASON_TOTALS_FILE):
        df = pd.read_csv(SEASON_TOTALS_FILE)
        return {row["Player"]: row["Points"] for _, row in df.iterrows()}
    else:
        return {player: 0 for player in PLAYERS}

def load_race_scores():
    if os.path.exists(RACE_SCORES_FILE):
        df = pd.read_csv(RACE_SCORES_FILE)
        data = {}
        for race in df["Race"].unique():
            row = df[df["Race"] == race].iloc[0]
            data[race] = {
                player: row[player] if player in row else 0
                for player in PLAYERS
            }
        return data
    else:
        return {}

def load_sprint_results():
    if os.path.exists(SPRINT_RESULTS_FILE):
        df = pd.read_csv(SPRINT_RESULTS_FILE)
        data = {}
        for race in df["Race"].unique():
            row = df[df["Race"] == race].iloc[0]
            data[race] = [row[f"P{i+1}"] if pd.notna(row[f"P{i+1}"]) else "" for i in range(8)]
        return data
    else:
        return {race: [""]*8 for race in SPRINT_RACES}

def load_manual_points():
    if os.path.exists(MANUAL_POINTS_FILE):
        df = pd.read_csv(MANUAL_POINTS_FILE)
        totals = {player: 0 for player in PLAYERS}

        for _, row in df.iterrows():
            totals[row["Player"]] = row["Points"]

        return totals
    else:
        return {player: 0 for player in PLAYERS}

def save_manual_points():
    rows = [
        {"Player": player, "Points": points}
        for player, points in st.session_state.manual_points.items()
    ]
    pd.DataFrame(rows).to_csv(MANUAL_POINTS_FILE, index=False)

# -------------------------
# Session State Initialization
# -------------------------
if 'predictions' not in st.session_state:
    st.session_state.predictions = load_predictions()
if 'results' not in st.session_state:
    st.session_state.results = load_results()
if 'season_totals' not in st.session_state:
    st.session_state.season_totals = load_season_totals()
if 'race_scores' not in st.session_state:
    st.session_state.race_scores = load_race_scores()
if "sprint_results" not in st.session_state:
    st.session_state.sprint_results = load_sprint_results()
if "manual_points" not in st.session_state:
    st.session_state.manual_points = load_manual_points()

# -------------------------
# Migrate old session data
# -------------------------

# Make sure every player exists in season_totals
for player in PLAYERS:
    if player not in st.session_state.season_totals:
        st.session_state.season_totals[player] = 0

# Make sure every race has every player
for race in RACES:
    if race not in st.session_state.predictions:
        st.session_state.predictions[race] = {}

    for player in PLAYERS:
        if player not in st.session_state.predictions[race]:
            st.session_state.predictions[race][player] = [""] * 22
        else:
            # Expand old predictions if they have fewer than 22 drivers
            current = st.session_state.predictions[race][player]

            if len(current) < 22:
                st.session_state.predictions[race][player] = (
                    current + [""] * (22 - len(current))
                )

# Make sure every race has a results list
for race in RACES:
    if race not in st.session_state.results:
        st.session_state.results[race] = [""] * 22

# Make sure race_scores contains every player for every race
for race in RACES:
    if race not in st.session_state.race_scores:
        st.session_state.race_scores[race] = {}

    for player in PLAYERS:
        if player not in st.session_state.race_scores[race]:
            st.session_state.race_scores[race][player] = 0

# -------------------------
# Make sure all races and players exist
# -------------------------
for race in RACES:
    if race not in st.session_state.predictions:
        st.session_state.predictions[race] = {}

    for player in PLAYERS:
        if player not in st.session_state.predictions[race]:
            st.session_state.predictions[race][player] = [""] * 22

        # Make sure every prediction list has 22 positions
        if len(st.session_state.predictions[race][player]) < 22:
            st.session_state.predictions[race][player] += [""] * (
                22 - len(st.session_state.predictions[race][player])
            )

for race in RACES:
    if race not in st.session_state.results:
        st.session_state.results[race] = [""] * 22

# -------------------------
# Scoring function
# -------------------------
def calculate_scores(predictions, results):
    score = 0
    podium = results[:3]
    for i, driver in enumerate(predictions):
        if not driver:
            continue
        if driver == results[i]:
            score += 3
            if i == 0:
                score += 3
        elif driver in podium and i < 3:
            score += 1
    return score

def calculate_sprint_points():
    totals = {driver: 0 for driver in DRIVERS}

    for race, results in st.session_state.sprint_results.items():
        for pos, driver in enumerate(results):
            if driver:
                totals[driver] += SPRINT_POINTS_SYSTEM[pos]

    return totals

# -------------------------
# CSV Saving Helpers
# -------------------------
def save_predictions_csv():
    rows = []
    for race, race_preds in st.session_state.predictions.items():
        for player, preds in race_preds.items():
            row = {"Race": race, "Player": player}
            row.update({f"P{i+1}": driver for i, driver in enumerate(preds)})
            rows.append(row)
    pd.DataFrame(rows).to_csv(PREDICTIONS_FILE, index=False)

def save_results_csv():
    rows = []
    for race, results in st.session_state.results.items():
        row = {"Race": race}
        row.update({f"P{i+1}": driver for i, driver in enumerate(results)})
        rows.append(row)
    pd.DataFrame(rows).to_csv(RESULTS_FILE, index=False)

def save_season_totals_csv():
    rows = []
    for player, total in st.session_state.season_totals.items():
        rows.append({"Player": player, "Points": total})
    pd.DataFrame(rows).to_csv(SEASON_TOTALS_FILE, index=False)

def save_race_scores_csv():
    rows = []
    for race, scores in st.session_state.race_scores.items():
        row = {"Race": race}
        row.update(scores)
        rows.append(row)
    pd.DataFrame(rows).to_csv(RACE_SCORES_FILE, index=False)

def save_sprint_results():
    rows = []
    for race, results in st.session_state.sprint_results.items():
        row = {"Race": race}
        row.update({f"P{i+1}": driver for i, driver in enumerate(results)})
        rows.append(row)
    pd.DataFrame(rows).to_csv(SPRINT_RESULTS_FILE, index=False)

# -------------------------
# Get championship order
# -------------------------
def get_championship_order():

    driver_totals = {
        driver: 0
        for driver in DRIVERS
    }

    # Race points
    for race, results in st.session_state.results.items():

        for pos, driver in enumerate(results):

            if not driver:
                continue

            if driver not in driver_totals:
                driver_totals[driver] = 0

            if pos < len(F1_POINTS):
                driver_totals[driver] += F1_POINTS[pos]

    # Sprint points
    for race, results in st.session_state.sprint_results.items():

        for pos, driver in enumerate(results):

            if not driver:
                continue

            if driver not in driver_totals:
                driver_totals[driver] = 0

            if pos < len(SPRINT_POINTS_SYSTEM):
                driver_totals[driver] += SPRINT_POINTS_SYSTEM[pos]

    return sorted(
        driver_totals.keys(),
        key=lambda driver: driver_totals[driver],
        reverse=True
    )

# -------------------------
# Streamlit UI
# -------------------------
st.title("F1 Race Predictions Tracker")
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    ["Enter Predictions", "Race Results", "Sprint Results", "Race Breakdown",
     "Season Leaderboard", "Drivers' Championship", "Manual Bonus Points"]
)

# -------------------------
# Tab 1: Enter Predictions
# -------------------------
with tab1:
    st.header("Enter Predictions")
    race_name = st.selectbox("Select Race", list(RACES.keys()), key="select_race_predictions")

    for player in PLAYERS:
        st.subheader(player)
        selections = st.session_state.predictions[race_name][player]

        for i in range(22):
            chosen = set(
                d
                for idx, d in enumerate(selections)
                if d and idx != i
            )

            # IMPORTANT:
            # Only drivers actually racing at this GP
            # are available for predictions.
            race_order = get_race_driver_order(race_name)

            available_options = [""] + [
                driver
                for driver in race_order
                if driver not in chosen or driver == selections[i]
            ]

            selections[i] = st.selectbox(
                f"Position {i + 1}",
                options=available_options,
                index=(
                    available_options.index(selections[i])
                    if selections[i] in available_options
                    else 0
                ),
                key=f"pred_{race_name}_{player}_{i}"
            )

        st.session_state.predictions[race_name][player] = selections

        if st.button(f"Submit {player}'s Predictions", key=f"submit_{race_name}_{player}"):
            st.success(f"{player}'s predictions submitted!")
            save_predictions_csv()

# -------------------------
# Tab 2: Race Results
# -------------------------
with tab2:
    st.header("Enter Race Results")
    race_name_results = st.selectbox("Select Race", list(RACES.keys()), key="select_race_results")
    selections = st.session_state.results[race_name_results]

    for i in range(22):
        chosen = set(
            d
            for idx, d in enumerate(selections)
            if d and idx != i
        )

        race_order = get_race_driver_order(race_name_results)

        available_options = [""] + [
            driver
            for driver in race_order
            if driver not in chosen or driver == selections[i]
        ]

        selections[i] = st.selectbox(
            f"Position {i + 1}",
            options=available_options,
            index=(
                available_options.index(selections[i])
                if selections[i] in available_options
                else 0
            ),
            key=f"result_{race_name_results}_{i}"
        )

    st.session_state.results[race_name_results] = selections

    if st.button("Submit Results"):
        if race_name_results in st.session_state.race_scores:
            old_scores = st.session_state.race_scores[race_name_results]
            for player, pts in old_scores.items():
                st.session_state.season_totals.setdefault(player, 0)
                st.session_state.season_totals[player] -= pts

        race_points = {}
        for player in PLAYERS:
            pred = st.session_state.predictions.get(race_name_results, {}).get(player, [""]*22)
            points = calculate_scores(pred, selections)
            race_points[player] = points
            st.session_state.season_totals[player] += points

        st.session_state.race_scores[race_name_results] = race_points
        st.success("Results submitted successfully!")

        save_results_csv()
        save_season_totals_csv()
        save_race_scores_csv()

# -------------------------
# Tab 3: Sprint Results
# -------------------------
with tab3:
    st.header("Enter Sprint Results")

    sprint_race = st.selectbox("Select Sprint Race", SPRINT_RACES)

    selections = st.session_state.sprint_results[sprint_race]

    for i in range(8):
        chosen = set(
            d
            for idx, d in enumerate(selections)
            if d and idx != i
        )

        race_order = get_race_driver_order(sprint_race)

        available = [""] + [
            driver
            for driver in race_order
            if driver not in chosen or driver == selections[i]
        ]

        selections[i] = st.selectbox(
            f"Position {i + 1}",
            options=available,
            index=(
                available.index(selections[i])
                if selections[i] in available
                else 0
            ),
            key=f"sprint_{sprint_race}_{i}"
        )

    st.session_state.sprint_results[sprint_race] = selections

    if st.button("Submit Sprint Results"):
        save_sprint_results()
        st.success("Sprint results saved!")

# -------------------------
# Tab 4: Race Breakdown
# -------------------------
with tab4:
    st.header("Race Breakdown")
    race_name_breakdown = st.selectbox(
        "Select Race", list(RACES.keys()), key="select_race_breakdown"
    )

    if race_name_breakdown in st.session_state.results:
        results = st.session_state.results[race_name_breakdown]

        st.subheader("Official Results")
        df_results = pd.DataFrame({
            "Position": [f"P{i+1}" for i in range(22)],
            "Driver": results
        }).set_index("Position")
        st.table(df_results)

        st.subheader("Predictions & Points")
        predictions_data = {}
        for player in PLAYERS:
            preds = st.session_state.predictions.get(race_name_breakdown, {}).get(player, [""]*22)
            points = []
            for i, driver in enumerate(preds):
                if not driver:
                    pts = 0
                elif driver == results[i]:
                    pts = 3 + (3 if i == 0 else 0)
                elif driver in results[:3] and i < 3:
                    pts = 1
                else:
                    pts = 0
                points.append(f"{driver} ({pts} pts)" if driver else "")
            predictions_data[player] = points

        st.table(pd.DataFrame(predictions_data, index=[f"P{i+1}" for i in range(22)]).rename_axis(index=None))
    else:
        st.info("No results for this race yet.")

# -------------------------
# Tab 5: Season Leaderboard
# -------------------------
with tab5:
    st.header("Season Leaderboard")
    leaderboard_totals = {
        player: st.session_state.season_totals.get(player, 0)
                + st.session_state.manual_points.get(player, 0)
        for player in PLAYERS
    }

    leaderboard = sorted(
        leaderboard_totals.items(),
        key=lambda x: x[1],
        reverse=True
    )
    df_leaderboard = pd.DataFrame({
        "Player": [player for player, _ in leaderboard],
        "Points": [points for _, points in leaderboard]
    })
    st.dataframe(df_leaderboard.set_index("Player"), use_container_width=True)

    st.subheader("Points Progression Over Season")
    races_done = [
        race for race in RACES.keys()
        if any(
            driver != ""
            for driver in st.session_state.results.get(race, [])
        )
    ]
    if races_done:
        progression_data = {player: [] for player in PLAYERS}
        for race in races_done:
            for player in PLAYERS:
                last_points = progression_data[player][-1] if progression_data[player] else 0
                progression_data[player].append(last_points + st.session_state.race_scores[race].get(player, 0))
        df_progression = pd.DataFrame(progression_data, index=races_done)
        for player in PLAYERS:
            bonus = st.session_state.manual_points.get(player, 0)

            if bonus != 0:
                df_progression[player] += bonus
        fig = go.Figure()

        for player in df_progression.columns:
            fig.add_trace(go.Scatter(
                x=df_progression.index,
                y=df_progression[player],
                mode='lines+markers',
                name=player,
                hovertemplate="<b>%{fullData.name}</b><br>Points: %{y}<extra></extra>"
            ))

        fig.update_layout(
            height=600,
            legend=dict(
                orientation="h",
                y=-0.3
            )
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No races completed yet to show progression.")

# -------------------------
# Tab 6: Drivers' Championship
# -------------------------
with tab6:
    st.header("Drivers' Championship Standings")

    # Get completed races ONLY
    races_done = [
        race for race in RACES.keys()
        if any(
            driver != ""
            for driver in st.session_state.results.get(race, [])
        )
    ]

    # -------------------------
    # Championship Totals
    # -------------------------
    driver_totals = {
        driver: 0
        for driver in DRIVERS
    }

    # Make sure any driver appearing in results is included
    for race in races_done:
        race_results = st.session_state.results.get(
            race,
            [""] * 22
        )

        sprint_results = st.session_state.sprint_results.get(
            race,
            [""] * 8
        )

        for driver in race_results:
            if driver and driver not in driver_totals:
                driver_totals[driver] = 0

        for driver in sprint_results:
            if driver and driver not in driver_totals:
                driver_totals[driver] = 0

    # -------------------------
    # Calculate Race + Sprint Points
    # -------------------------
    for race in races_done:

        race_results = st.session_state.results[race]

        sprint_results = st.session_state.sprint_results.get(
            race,
            [""] * 8
        )

        # Race points
        for pos, driver in enumerate(race_results):

            if not driver:
                continue

            if pos < len(F1_POINTS):
                driver_totals[driver] += F1_POINTS[pos]

        # Sprint points
        if race in SPRINT_RACES:

            for pos, driver in enumerate(sprint_results):

                if not driver:
                    continue

                if pos < len(SPRINT_POINTS_SYSTEM):
                    driver_totals[driver] += SPRINT_POINTS_SYSTEM[pos]

    # -------------------------
    # Sort standings
    # -------------------------
    sorted_drivers = sorted(
        driver_totals.items(),
        key=lambda x: x[1],
        reverse=True
    )

    # -------------------------
    # Standings Table
    # -------------------------
    df_drivers_champ = pd.DataFrame({
        "Position": [
            f"P{i+1}"
            for i in range(len(sorted_drivers))
        ],
        "Driver": [
            driver
            for driver, points in sorted_drivers
        ],
        "Points": [
            points
            for driver, points in sorted_drivers
        ]
    }).set_index("Position")

    st.table(df_drivers_champ)

    # -------------------------
    # Progression Chart
    # -------------------------
    st.subheader("Drivers' Points Progression Over Season")

    if races_done:

        # ---------------------------------
        # Running championship totals
        # ---------------------------------
        running_totals = {
            driver: 0
            for driver in driver_totals.keys()
        }

        # ---------------------------------
        # Work out each driver's team
        # at every completed race
        # ---------------------------------
        driver_team_history = {
            driver: []
            for driver in driver_totals.keys()
        }

        # Start with their normal team
        current_teams = {
            driver: DRIVER_TEAMS.get(driver, "Unknown")
            for driver in driver_totals.keys()
        }

        for race in races_done:

            overrides = RACE_DRIVER_OVERRIDES.get(race, [])

            # Apply transfers/substitutions for this race
            for change in overrides:

                driver = change["driver"]

                if change["type"] == "transfer":
                    current_teams[driver] = change["to_team"]

                elif change["type"] == "in":
                    current_teams[driver] = change["team"]

            # Save each driver's team for this race
            for driver in driver_team_history:
                driver_team_history[driver].append(
                    current_teams.get(driver, "Unknown")
                )

        # ---------------------------------
        # Calculate progression
        # ---------------------------------
        progression_data = {
            driver: []
            for driver in driver_totals.keys()
        }

        for race_index, race in enumerate(races_done):

            race_results = st.session_state.results[race]

            sprint_results = st.session_state.sprint_results.get(
                race,
                [""] * 8
            )

            # Race points
            for pos, driver in enumerate(race_results):

                if not driver:
                    continue

                if pos < len(F1_POINTS):
                    running_totals[driver] += F1_POINTS[pos]

            # Sprint points
            if race in SPRINT_RACES:

                for pos, driver in enumerate(sprint_results):

                    if not driver:
                        continue

                    if pos < len(SPRINT_POINTS_SYSTEM):
                        running_totals[driver] += SPRINT_POINTS_SYSTEM[pos]

            # Save current total
            for driver in progression_data:
                progression_data[driver].append(
                    running_totals[driver]
                )

        df_progression = pd.DataFrame(
            progression_data,
            index=races_done
        )

        # ---------------------------------
        # Plotly graph
        # ---------------------------------
        fig = go.Figure()

        # Add each driver's graph as colored segments
        for driver in df_progression.columns:

            points = df_progression[driver].tolist()
            teams = driver_team_history[driver]

            if not points:
                continue

            # ---------------------------------
            # Split line whenever team changes
            # ---------------------------------
            segment_start = 0

            for i in range(1, len(points) + 1):

                # End of graph OR team changes after this race
                team_changed = (
                    i < len(points)
                    and teams[i] != teams[i - 1]
                )

                if i == len(points) or team_changed:

                    segment_end = i

                    # Include the next point as well when
                    # a team changes so the lines connect
                    if team_changed:
                        segment_end = i + 1

                    segment_x = races_done[
                        segment_start:segment_end
                    ]

                    segment_y = points[
                        segment_start:segment_end
                    ]

                    team = teams[segment_start]

                    team_color = TEAM_COLORS.get(
                        team,
                        "#999999"
                    )

                    fig.add_trace(
                        go.Scatter(
                            x=segment_x,
                            y=segment_y,
                            mode="lines+markers",
                            name=driver,
                            legendgroup=driver,
                            showlegend=(segment_start == 0),
                            line=dict(
                                color=team_color
                            ),
                            hovertemplate=(
                                "<b>%{fullData.name}</b>"
                                "<br>Points: %{y}"
                                "<extra></extra>"
                            )
                        )
                    )

                    segment_start = i

        # ---------------------------------
        # Graph layout
        # ---------------------------------
        fig.update_layout(
            height=600,
            legend=dict(
                orientation="h",
                y=-0.3
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No completed races yet.")

# -------------------------
# Tab 7: Manual Bonus Points
# -------------------------
with tab7:
    st.header("Manual Bonus Points")

    player = st.selectbox(
        "Select Player",
        PLAYERS,
        key="manual_bonus_player"
    )

    bonus = st.number_input(
        "Points to Add",
        min_value=-1000,
        max_value=1000,
        value=0,
        step=1
    )

    if st.button("Apply Bonus Points"):
        st.session_state.manual_points[player] += bonus
        save_manual_points()
        st.success(f"{bonus} points applied to {player}")

    st.subheader("Current Manual Points")

    manual_df = pd.DataFrame({
        "Player": PLAYERS,
        "Manual Points": [
            st.session_state.manual_points.get(p, 0)
            for p in PLAYERS
        ]
    })

    st.table(manual_df.set_index("Player"))