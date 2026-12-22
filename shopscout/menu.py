def show_menu(book_count, last_scrape, api_count, logged_in):
    print("=========================================")
    print("SHOPSCOUT - E-COMMERCE DATA COLLECTOR")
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
           
