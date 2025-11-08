#abrham tesfaye kasaye
#aberhamtesfaye@gmail.com
import requests
from html.parser import HTMLParser
import argparse

class TableParser(HTMLParser):
    """Parses table cells from HTML."""
    def __init__(self):
        super().__init__()
        self.in_td = False
        self.cells = []

    def handle_starttag(self, tag, attrs):
        if tag == "td":
            self.in_td = True

    def handle_endtag(self, tag):
        if tag == "td":
            self.in_td = False

    def handle_data(self, data):
        if self.in_td:
            text = data.strip()
            if text:
                self.cells.append(text)

def fetch_ascii_art(url):
    # Step 1: Fetch HTML content
    response = requests.get(url)
    response.raise_for_status()

    # Step 2: Parse table data
    parser = TableParser()
    parser.feed(response.text)

    cells = parser.cells

    # Step 3: Find where the numeric rows start
    # First few cells are headers like "x-coordinate"
    # So we skip until we reach the first number.
    start_index = 0
    for i, cell in enumerate(cells):
        if cell.isdigit():
            start_index = i
            break
    cells = cells[start_index:]

    # Step 4: Group every 3 cells → (x, char, y)
    rows = [cells[i:i+3] for i in range(0, len(cells), 3)]

    # Step 5: Extract numeric x,y and character
    points = []
    for r in rows:
        if len(r) == 3:
            try:
                x = int(r[0])
                char = r[1]
                y = int(r[2])
                points.append((x, y, char))
            except ValueError:
                continue

    # Step 6: Determine grid size
    max_x = max(p[0] for p in points)
    max_y = max(p[1] for p in points)

    # Step 7: Create grid filled with spaces
    grid = [[" " for _ in range(max_x + 1)] for _ in range(max_y + 1)]

    # Step 8: Plot characters
    for x, y, char in points:
        grid[y][x] = char

    # Step 9: Render
    # on render it is reversed because on test the F was upside down
    art = "\n".join("".join(row) for row in reversed(grid))
    return art

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ASCII Art Viewer")
    parser.add_argument("--url", required=True, help="Published Google Docs URL")
    args = parser.parse_args()

    art = fetch_ascii_art(args.url)
    print(art)
