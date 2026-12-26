from shopscout.storage import load_json, save_json


def show_menu(book_count, last_scrape, api_count, logged_in):
    print("=========================================")
    print("               SenPisem")
    print("=========================================")
    print("Books: " + str(book_count) + " (last scrape " + last_scrape + ")")
    print("API products: " + str(api_count))
    if logged_in == True:
        print("You are logged in.")
    else:
        print("You are not logged in.")
    print("1. Scrape book catalogue")
    print("2. Scrape book details")
    print("3. Download products from API")
    print("4. API login / profile / logout")
    print("5. Search, filter and sort products")
    print("6. Product details and price history")
    print("7. Price and stock change report")
    print("8. Statistics and category report")
    print("9. Export data (CSV / JSON)")
    print("10. Settings")
    print("11. Request log and cache status")
    print("0. Exit")
    print("========================================")


def ask_choice():
    while True:
        choice = input("Enter your choice (0-11): ").strip()
        if choice == "":
            print("Please enter a choice.")
        elif not choice.isdigit():
            print("Please enter a number, not letters.")
        elif int(choice) < 0 or int(choice) > 11:
            print("Invalid choice. Please enter a number between 0 and 11.")
        else:
            return int(choice)


def settings_menu():
    config = load_json("config.json", {})
    items = [
        ("Delay in seconds", "http", "delay_seconds"),
        ("Read timeout in seconds", "http", "read_timeout"),
        ("Cache time in minutes", "cache", "ttl_minutes"),
        ("API page size", "api", "page_size"),
    ]

    number = 1
    for name, section, key in items:
        print(str(number) + ". " + name + ": " + str(config[section][key]))
        number += 1

    choice = input("Setting to change (1-4, Enter to go back): ").strip()
    if choice not in ["1", "2", "3", "4"]:
        return

    value = input("New value: ").strip()
    if not value.isdecimal() or int(value) < 1:
        print("Value must be a whole number, 1 or more.")
        return

    name, section, key = items[int(choice) - 1]
    config[section][key] = int(value)
    save_json("config.json", config)
    print("Saved. Restart the program to apply.")
