CAMPUSCONNECT - QUICK START (Windows)

1. Extract the ZIP folder.
2. Open the CampusConnect folder in VS Code or PyCharm.
3. Open Terminal in that folder.
4. Create a virtual environment (recommended):
       py -m venv .venv
5. Activate it:
       .venv\Scripts\activate
6. Install Flask:
       py -m pip install -r requirements.txt
7. Run the app:
       py app.py
8. Open this address in your browser:
       http://127.0.0.1:5000

The SQLite database (campusconnect.db) is created automatically the first time the app runs.

DEMO DATA
The app starts with sample attendance, assignments, expenses and campus events.
Add/edit data in the app to demonstrate the working features.

PROJECT TECHNOLOGIES
- HTML: page structure
- CSS: responsive layout and styling
- JavaScript: navigation, form handling, fetch API and dynamic updates
- Python Flask: backend routes and validation
- SQLite: relational database and SQL queries

IMPORTANT
This is a classroom demonstration project. The sample profile is not a real login system.

DEPLOY ON VERCEL
- public/static/ is a copy of static/ so Vercel's CDN serves the CSS/JS. If you edit static/, copy the files to public/static/ too.
- On Vercel the database lives in /tmp, so added data resets when the function restarts (sample data is re-created automatically).
- Push this folder to GitHub and import it at vercel.com/new, or run: vercel --prod
