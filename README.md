# Database Manager

A Flask-based web application for managing SQLite databases. This tool allows you to create, switch between, and manipulate databases, tables, and data through a user-friendly web interface.

## Features

- **Database Management**: Create, switch, and drop SQLite databases
- **Table Operations**: Create tables with custom columns and constraints
- **Data Manipulation**: Insert, view, edit, and delete rows in tables
- **SQL Query Builder**: Build SELECT queries visually by selecting tables and columns
- **Direct SQL Execution**: Execute custom SQL queries directly
- **Responsive UI**: Clean, modern web interface

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd codespaces-flask
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to `http://127.0.0.1:5000`

## Usage

### Creating a Database
- Use the "Create Database" form in the sidebar to create a new SQLite database file.

### Creating Tables
- Select a database from the sidebar.
- Use the "Create New Table" section to define table structure with columns, data types, and constraints.

### Managing Data
- Click on a table name in the sidebar to view its data.
- Use the "Insert Data" form to add new rows.
- Click the edit icon next to a row to modify it.
- Click the delete icon to remove rows.

### SQL Query Builder
- Select one or more tables from the "Select Tables" checkboxes.
- Choose columns from the dynamically loaded column lists.
- Click "Build and Execute Query" to run the SELECT query and view results with column headers.

### Direct SQL Queries
- Use the "Execute SQL Query" textarea to run custom SQL commands.
- SELECT queries will display results in a table format with headers.
- Other queries (INSERT, UPDATE, DELETE) will show success messages.

## Project Structure

```
codespaces-flask/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── db_manager.db          # Default database file
├── static/
│   └── main.css          # Stylesheet
├── templates/
│   ├── index.html        # Main dashboard
│   ├── table.html        # Table view page
│   ├── edit_row.html     # Edit row form
│   └── query_result.html # Query results page
└── README.md             # This file
```

## Technologies Used

- **Flask**: Web framework
- **Flask-SQLAlchemy**: ORM (though not heavily used in this version)
- **Flask-WTF**: Form handling
- **SQLite**: Database engine
- **HTML/CSS/JavaScript**: Frontend

## Recent Fixes

- Fixed SQL Query Builder column selection issue caused by duplicate HTML IDs
- Added column headers to query result tables for better readability

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).
