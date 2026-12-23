from shopscout.menu import show_menu, ask_choice
from shopscout.storage import load_json


def main():
    while True:
        products = load_json("data/products.json", [])
        book_count = 0
        api_count = 0
        for product in products:
            try:
                if product["source"] == "api":
                    api_count += 1
                elif product["source"] == "books":
                    book_count += 1
            except KeyError:
                print("Product has no source")

        show_menu(book_count, "never", api_count, False)
        try:
            choice = ask_choice()
        except KeyboardInterrupt:
            print()
            answer = input("Exit ShopScout? (Y/N): ").strip().upper()
            if answer == "Y":
                print("Goodbye!")
                break
            continue

        if choice == 0:
            print("Goodbye!")
            break

        print("Option " + str(choice) + " is not ready yet.")


main()