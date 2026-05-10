import helix

def main():
    # Connect to the local Ferrari
    db = helix.Client(host="http://localhost:6969")

    # Test health
    if db.health():
        print("HelixDB is screaming fast and ready!")
    else:
        print("Uh oh, HelixDB is not healthy. Check your connection and try again.")


if __name__ == "__main__":
    main()
