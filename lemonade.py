#!/usr/bin/env python3
"""
LEMONADE STAND
A faithful recreation of the 1979 classic by Bob Jamison.
Terminal-based, just like the good old days.
"""

import math
import random
import sys
import os

# --- ANSI Colors ---
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
YELLOW = "\033[33m"
BRIGHT_YELLOW = "\033[93m"
GREEN = "\033[32m"
BRIGHT_GREEN = "\033[92m"
RED = "\033[31m"
BRIGHT_RED = "\033[91m"
CYAN = "\033[36m"
BRIGHT_CYAN = "\033[96m"
WHITE = "\033[97m"
BLUE = "\033[34m"
BRIGHT_BLUE = "\033[94m"
MAGENTA = "\033[35m"
BG_YELLOW = "\033[43m"
BG_BLUE = "\033[44m"
BG_RED = "\033[41m"
BG_CYAN = "\033[46m"

# --- Game Constants ---
STARTING_MONEY = 2.00
TOTAL_DAYS = 12
BASE_DEMAND = 30       # S2: base demand at 10 cents, sunny, no ads
BASE_PRICE = 10        # P9: demand formula pivot (cents)
SIGN_COST = 0.15       # S3: cost per sign
AD_DECAY = 0.5         # C9: exponential decay rate for advertising
MAX_PRICE = 100        # cents
MAX_SIGNS = 50


def clear_screen():
    os.system("clear" if os.name == "posix" else "cls")


def pause(msg="Press ENTER to continue..."):
    input(f"\n{DIM}{msg}{RESET}")


def print_banner(text, color=BRIGHT_YELLOW, width=58):
    border = "=" * width
    padding = (width - len(text)) // 2
    print(f"{color}{border}")
    print(f"{' ' * padding}{BOLD}{text}{RESET}{color}")
    print(f"{border}{RESET}")


def print_box(lines, color=CYAN, width=58):
    print(f"{color}+{'-' * (width - 2)}+")
    for line in lines:
        stripped = strip_ansi(line)
        pad = width - 4 - len(stripped)
        if pad < 0:
            pad = 0
        print(f"{color}| {RESET}{line}{' ' * pad}{color} |")
    print(f"+{'-' * (width - 2)}+{RESET}")


def strip_ansi(s):
    import re
    return re.sub(r'\033\[[0-9;]*m', '', s)


def dollar(amount):
    return f"${amount:.2f}"


def title_screen():
    clear_screen()
    art = f"""{BRIGHT_YELLOW}
    .__                                            .___
    |  |   ____   _____   ____   ____ _____     __| _/____
    |  | _/ __ \\ /     \\ /  _ \\ /    \\\\__  \\   / __ |/ __ \\
    |  |_\\  ___/|  Y Y  (  <_> )   |  \\/ __ \\_/ /_/ \\  ___/
    |____/\\___  >__|_|  /\\____/|___|  (____  /\\____ |\\___  >
              \\/      \\/            \\/     \\/      \\/    \\/
{RESET}{BRIGHT_GREEN}
              ___  _              _
             / __|| |_ __ _ _ _ | |
             \\__ \\|  _/ _` | ' \\| |_
             |___/ \\__\\__,_|_||_|_(_)
{RESET}
{DIM}  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~{RESET}
{YELLOW}        A faithful recreation of the 1979
         classic by Bob Jamison for Apple II{RESET}
{DIM}  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~{RESET}

{WHITE}  You have {BRIGHT_GREEN}{dollar(STARTING_MONEY)}{WHITE} and {BRIGHT_CYAN}{TOTAL_DAYS} days{WHITE} to make
  as much money as you can selling lemonade.{RESET}

{DIM}  Each day you decide:
    1. How many glasses to make
    2. How many advertising signs to buy
    3. What price to charge per glass

  Weather, random events, and your business
  savvy will determine your fate!{RESET}
"""
    print(art)
    pause("Press ENTER to start your lemonade empire...")


def get_cost_per_glass(day):
    if day <= 2:
        return 0.02
    elif day <= 6:
        return 0.04
    else:
        return 0.05


def generate_weather(day):
    """Returns (weather_type, display_name, description, R1 multiplier)."""
    if day <= 2:
        return "sunny", "SUNNY", "Bright and sunny skies", 1.0

    roll = random.random()
    if roll < 0.6:
        return "sunny", "SUNNY", "Clear skies and sunshine", 1.0
    elif roll < 0.8:
        # Cloudy -- R1 varies
        r1 = 0.3 + random.random() * 0.4  # 0.3 to 0.7
        return "cloudy", "CLOUDY", "Overcast with a chance of rain", r1
    else:
        return "hot", "HOT AND DRY", "A heat wave is predicted!", 2.0


def check_thunderstorm(weather_type, day):
    if day <= 2:
        return False
    if weather_type == "cloudy" and random.random() < 0.25:
        return True
    return False


def check_street_construction(weather_type, day, thunderstorm):
    if day <= 2:
        return False, False
    if thunderstorm:
        return False, False
    if weather_type == "hot":
        return False, False
    if random.random() < 0.25:
        # 50% chance construction workers buy all your lemonade
        workers_buy = random.random() < 0.5
        return True, workers_buy
    return False, False


def calc_demand(price_cents, signs, r1):
    """Calculate customer demand based on the original formula."""
    if price_cents <= 0:
        return 0

    # Base demand from price (N1)
    if price_cents < BASE_PRICE:
        n1 = ((BASE_PRICE - price_cents) / BASE_PRICE) * 0.8 * BASE_DEMAND + BASE_DEMAND
    else:
        n1 = (BASE_PRICE ** 2) * BASE_DEMAND / (price_cents ** 2)

    # Advertising boost: V = 1 - e^(-0.5 * signs)
    v = 1.0 - math.exp(-AD_DECAY * signs)

    # Final demand
    demand = r1 * n1 * (1.0 + v)
    return int(demand)


def get_int_input(prompt, min_val, max_val):
    while True:
        try:
            raw = input(prompt).strip()
            if raw == "":
                return min_val
            val = int(raw)
            if val < min_val or val > max_val:
                print(f"{RED}  Please enter a number between {min_val} and {max_val}.{RESET}")
                continue
            return val
        except ValueError:
            print(f"{RED}  That's not a valid number. Try again.{RESET}")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{YELLOW}Quitting game. Thanks for playing!{RESET}")
            sys.exit(0)


def weather_art(weather_type):
    if weather_type == "sunny":
        return f"""{BRIGHT_YELLOW}
        \\   |   /
      '-.   -   .-'       TODAY'S FORECAST:
     ---  (   )  ---       {BOLD}SUNNY{RESET}{BRIGHT_YELLOW}
      .-'   -   '-.       Perfect lemonade weather!
        /   |   \\{RESET}"""
    elif weather_type == "cloudy":
        return f"""{WHITE}
          .-~~~-.
    .- ~ ~-(       )_ _        TODAY'S FORECAST:
   /                    ~ -.   {BOLD}CLOUDY{RESET}{WHITE}
  |     {DIM}({WHITE})  {DIM}({WHITE})             \\   Could rain...
   \\                       ./
    ~- ._ _ _ _ _ _ . -~{RESET}"""
    else:  # hot
        return f"""{BRIGHT_RED}
     \\  \\ | /  /
      '. \\|/ .'         TODAY'S FORECAST:
     -- ( @ ) --         {BOLD}{BRIGHT_RED}HOT AND DRY!{RESET}{BRIGHT_RED}
      .' /|\\ '.         A HEAT WAVE IS COMING!
     /  / | \\  \\
    '  '  '  '  '{RESET}"""


def thunderstorm_art():
    return f"""{BRIGHT_YELLOW}
          .-~~~-.
    .- ~ ~-(       )_ _
   /                    ~ -.     {BOLD}{WHITE}THUNDERSTORM!!{RESET}{BRIGHT_YELLOW}
  |                         \\
   \\    {WHITE}/{BRIGHT_YELLOW}     {WHITE}/{BRIGHT_YELLOW}          ./    All your lemonade is
    ~- {WHITE}/{BRIGHT_YELLOW}_ _{WHITE}/{BRIGHT_YELLOW}_ _ _ . -~     ruined! No sales today!
       {WHITE}/ /{RESET}"""


def construction_art(workers_buy):
    if workers_buy:
        return f"""{YELLOW}
   _.---._
  |  {RED}///{RESET}{YELLOW}  |     {BOLD}{WHITE}STREET CONSTRUCTION!{RESET}{YELLOW}
  | {RED}/////{RESET}{YELLOW} |     Foot traffic is way down...
  |{RED}///////{RESET}{YELLOW}|     BUT the construction workers
  |_______|     bought ALL your lemonade
  |       |     at lunchtime!!! {BRIGHT_GREEN}$$$${RESET}"""
    else:
        return f"""{YELLOW}
   _.---._
  |  {RED}///{RESET}{YELLOW}  |     {BOLD}{WHITE}STREET CONSTRUCTION!{RESET}{YELLOW}
  | {RED}/////{RESET}{YELLOW} |     Hardly anyone can get to
  |{RED}///////{RESET}{YELLOW}|     your stand today.
  |_______|     Foot traffic is way down!
  |       |{RESET}"""


def lemonade_cup():
    return f"""{BRIGHT_YELLOW}
          ___
         |   |
         | ~ |
         | ~ |
         |___|
        /     \\{RESET}"""


def run_game():
    title_screen()
    assets = STARTING_MONEY
    total_profit = 0.0
    results = []

    for day in range(1, TOTAL_DAYS + 1):
        clear_screen()
        cost_per_glass = get_cost_per_glass(day)

        # --- Day Header ---
        print_banner(f"DAY {day} OF {TOTAL_DAYS}", BRIGHT_CYAN)
        print()

        # Cost event on day 3
        if day == 3:
            print(f"  {YELLOW}{BOLD}NEWS:{RESET}{YELLOW} Your mom quit giving you free sugar!{RESET}")
            print(f"  {DIM}Cost per glass has increased to {cost_per_glass * 100:.0f} cents.{RESET}")
            print()

        if day == 7:
            print(f"  {YELLOW}{BOLD}NEWS:{RESET}{YELLOW} Ingredient prices are going up!{RESET}")
            print(f"  {DIM}Cost per glass has increased to {cost_per_glass * 100:.0f} cents.{RESET}")
            print()

        # --- Status ---
        print_box([
            f"{WHITE}Assets:  {BRIGHT_GREEN}{BOLD}{dollar(assets)}{RESET}",
            f"{WHITE}Cost per glass:  {YELLOW}{cost_per_glass * 100:.0f} cents{RESET}",
            f"{WHITE}Sign cost:       {YELLOW}15 cents each{RESET}",
        ])
        print()

        # --- Weather ---
        weather_type, weather_name, weather_desc, r1 = generate_weather(day)
        print(weather_art(weather_type))
        print()

        # --- Max affordable glasses ---
        max_glasses_affordable = int(assets / cost_per_glass) if cost_per_glass > 0 else 1000
        max_glasses = min(max_glasses_affordable, 1000)

        remaining_after_glasses = assets  # will be calculated

        # --- Player Decisions ---
        print(f"  {BOLD}{WHITE}YOUR DECISIONS:{RESET}")
        print(f"  {DIM}(You have {dollar(assets)} to spend on glasses and signs){RESET}")
        print()

        # Glasses
        while True:
            glasses = get_int_input(
                f"  {BRIGHT_CYAN}How many glasses to make?{RESET} (0-{max_glasses}): ",
                0, max_glasses
            )
            glass_cost = glasses * cost_per_glass
            remaining = assets - glass_cost
            if remaining < 0:
                print(f"{RED}  You can't afford that many! (Cost: {dollar(glass_cost)}, You have: {dollar(assets)}){RESET}")
                continue
            break

        print(f"  {DIM}  -> Making {glasses} glasses for {dollar(glass_cost)}{RESET}")
        print()

        # Signs
        max_signs_affordable = int(remaining / SIGN_COST) if SIGN_COST > 0 else MAX_SIGNS
        max_signs = min(max_signs_affordable, MAX_SIGNS)

        while True:
            signs = get_int_input(
                f"  {BRIGHT_CYAN}How many signs to make?{RESET} (0-{max_signs}): ",
                0, max_signs
            )
            sign_cost = signs * SIGN_COST
            if glass_cost + sign_cost > assets:
                print(f"{RED}  You can't afford that! (Glasses: {dollar(glass_cost)} + Signs: {dollar(sign_cost)} > {dollar(assets)}){RESET}")
                continue
            break

        print(f"  {DIM}  -> Buying {signs} sign{'s' if signs != 1 else ''} for {dollar(sign_cost)}{RESET}")
        print()

        # Price
        price_cents = get_int_input(
            f"  {BRIGHT_CYAN}Price per glass in cents?{RESET} (1-{MAX_PRICE}): ",
            1, MAX_PRICE
        )
        print(f"  {DIM}  -> Charging {price_cents} cents per glass{RESET}")

        pause("Press ENTER to open for business...")

        # --- Simulate the Day ---
        clear_screen()
        print_banner(f"DAY {day} RESULTS", BRIGHT_GREEN)
        print()

        thunderstorm = check_thunderstorm(weather_type, day)
        construction, workers_buy = check_street_construction(weather_type, day, thunderstorm)

        expenses = glass_cost + sign_cost

        if thunderstorm:
            # Thunderstorm wipes out everything
            print(thunderstorm_art())
            print()
            glasses_sold = 0
            revenue = 0.0
        elif construction:
            print(construction_art(workers_buy))
            print()
            if workers_buy:
                # Workers buy everything at your price
                glasses_sold = glasses
                revenue = glasses_sold * (price_cents / 100.0)
            else:
                # Very low foot traffic
                demand = calc_demand(price_cents, signs, 0.1)
                glasses_sold = min(demand, glasses)
                revenue = glasses_sold * (price_cents / 100.0)
        else:
            # Normal day
            demand = calc_demand(price_cents, signs, r1)
            glasses_sold = min(demand, glasses)
            revenue = glasses_sold * (price_cents / 100.0)

        profit = revenue - expenses
        assets += profit
        total_profit += profit

        # Ensure assets don't go below 0 display (can still be negative internally)
        glasses_wasted = glasses - glasses_sold

        results.append({
            "day": day,
            "weather": weather_name,
            "glasses_made": glasses,
            "glasses_sold": glasses_sold,
            "price": price_cents,
            "signs": signs,
            "revenue": revenue,
            "expenses": expenses,
            "profit": profit,
            "assets": assets,
        })

        # --- Daily Report ---
        if not thunderstorm and not construction:
            print(lemonade_cup())
            print()

        profit_color = BRIGHT_GREEN if profit >= 0 else BRIGHT_RED
        profit_sign = "+" if profit >= 0 else ""

        report_lines = [
            f"{WHITE}Glasses made:     {BRIGHT_CYAN}{glasses}{RESET}",
            f"{WHITE}Glasses sold:     {BRIGHT_GREEN}{glasses_sold}{RESET}",
            f"{WHITE}Glasses wasted:   {BRIGHT_RED if glasses_wasted > 0 else DIM}{glasses_wasted}{RESET}",
            f"",
            f"{WHITE}Revenue:          {BRIGHT_GREEN}{dollar(revenue)}{RESET}",
            f"{WHITE}Expenses:         {RED}{dollar(expenses)}{RESET}",
            f"{WHITE}                  {'─' * 12}",
            f"{WHITE}Day's profit:     {profit_color}{BOLD}{profit_sign}{dollar(profit)}{RESET}",
            f"",
            f"{WHITE}Total assets:     {BRIGHT_GREEN}{BOLD}{dollar(assets)}{RESET}",
        ]
        print_box(report_lines, YELLOW)

        if assets <= 0:
            print()
            print(f"  {BRIGHT_RED}{BOLD}YOU'RE BANKRUPT!{RESET}")
            print(f"  {RED}You've run out of money. Game over!{RESET}")
            pause("Press ENTER to see your final report...")
            break

        if day < TOTAL_DAYS:
            pause("Press ENTER for the next day...")

    # --- Final Summary ---
    clear_screen()
    print()
    if assets <= 0:
        print(f"""{BRIGHT_RED}
     ____                        ___
    / ___| __ _ _ __ ___   ___  / _ \\__   _____ _ __
   | |  _ / _` | '_ ` _ \\ / _ \\| | | \\ \\ / / _ \\ '__|
   | |_| | (_| | | | | | |  __/| |_| |\\ V /  __/ |
    \\____|\\__,_|_| |_| |_|\\___| \\___/  \\_/ \\___|_|
{RESET}""")
    else:
        print(f"""{BRIGHT_GREEN}
     _____ _             _   ____                       _
    |  ___(_)_ __   __ _| | |  _ \\ ___ _ __   ___  _ __| |_
    | |_  | | '_ \\ / _` | | | |_) / _ \\ '_ \\ / _ \\| '__| __|
    |  _| | | | | | (_| | | |  _ <  __/ |_) | (_) | |  | |_
    |_|   |_|_| |_|\\__,_|_| |_| \\_\\___| .__/ \\___/|_|   \\__|
                                       |_|
{RESET}""")

    print_banner("LEMONADE STAND - FINAL RESULTS", BRIGHT_YELLOW)
    print()

    # Day-by-day table
    header = f"  {BOLD}{WHITE}{'Day':>3}  {'Weather':<12} {'Made':>4} {'Sold':>4} {'Price':>5} {'Signs':>5} {'Profit':>8} {'Assets':>8}{RESET}"
    print(header)
    print(f"  {DIM}{'─' * 56}{RESET}")

    for r in results:
        p_color = GREEN if r["profit"] >= 0 else RED
        print(
            f"  {WHITE}{r['day']:>3}  "
            f"{r['weather']:<12} "
            f"{r['glasses_made']:>4} "
            f"{r['glasses_sold']:>4} "
            f"{r['price']:>4}c "
            f"{r['signs']:>5} "
            f"{p_color}{dollar(r['profit']):>8}{RESET} "
            f"{BRIGHT_GREEN}{dollar(r['assets']):>8}{RESET}"
        )

    print(f"  {DIM}{'─' * 56}{RESET}")
    print()

    profit_color = BRIGHT_GREEN if total_profit >= 0 else BRIGHT_RED
    summary_lines = [
        f"{WHITE}Starting capital:     {DIM}{dollar(STARTING_MONEY)}{RESET}",
        f"{WHITE}Total profit:         {profit_color}{BOLD}{dollar(total_profit)}{RESET}",
        f"{WHITE}Final assets:         {BRIGHT_GREEN}{BOLD}{dollar(assets)}{RESET}",
        f"",
        f"{WHITE}Days played:          {BRIGHT_CYAN}{len(results)}{RESET}",
        f"{WHITE}Total glasses sold:   {BRIGHT_CYAN}{sum(r['glasses_sold'] for r in results)}{RESET}",
        f"{WHITE}Total glasses wasted: {RED}{sum(r['glasses_made'] - r['glasses_sold'] for r in results)}{RESET}",
        f"{WHITE}Profitable days:      {BRIGHT_GREEN}{sum(1 for r in results if r['profit'] > 0)}{RESET}",
    ]
    print_box(summary_lines, YELLOW, 58)
    print()

    # Rating
    if assets >= 20:
        rating = "LEMONADE TYCOON"
        rating_color = BRIGHT_YELLOW
        msg = "Incredible! You're a business genius!"
    elif assets >= 10:
        rating = "MASTER SELLER"
        rating_color = BRIGHT_GREEN
        msg = "Outstanding work! Your stand was a hit!"
    elif assets >= 5:
        rating = "GOOD BUSINESS"
        rating_color = GREEN
        msg = "Solid performance. Nice little operation."
    elif assets >= STARTING_MONEY:
        rating = "BREAK EVEN"
        rating_color = YELLOW
        msg = "You didn't lose money. That's... something."
    elif assets > 0:
        rating = "ROUGH SUMMER"
        rating_color = RED
        msg = "You lost money, but at least you're not broke."
    else:
        rating = "BANKRUPT"
        rating_color = BRIGHT_RED
        msg = "Maybe try a different career path."

    print(f"  {BOLD}{rating_color}RATING: {rating}{RESET}")
    print(f"  {DIM}{msg}{RESET}")
    print()

    # Play again?
    try:
        again = input(f"  {BRIGHT_CYAN}Play again? (y/n): {RESET}").strip().lower()
        if again in ("y", "yes"):
            run_game()
        else:
            print(f"\n  {YELLOW}Thanks for playing Lemonade Stand!{RESET}")
            print(f"  {DIM}See you next summer!{RESET}\n")
    except (EOFError, KeyboardInterrupt):
        print(f"\n  {YELLOW}Thanks for playing!{RESET}\n")


if __name__ == "__main__":
    run_game()
