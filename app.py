from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, IntegerField, SubmitField, TextAreaField, BooleanField
from wtforms.validators import DataRequired
import sqlite3
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db_manager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Ensure database file exists
if not os.path.exists('db_manager.db'):
    open('db_manager.db', 'w').close()

class ColumnForm(FlaskForm):
    name = StringField('Column Name', validators=[DataRequired()])
    type = SelectField('Data Type', choices=[
        ('INTEGER', 'Integer'),
        ('TEXT', 'Text'),
        ('REAL', 'Real'),
        ('BLOB', 'Blob'),
        ('NUMERIC', 'Numeric')
    ], validators=[DataRequired()])
    primary_key = BooleanField('Primary Key')
    not_null = BooleanField('Not Null')
    unique = BooleanField('Unique')
    default = StringField('Default Value')

class TableForm(FlaskForm):
    table_name = StringField('Table Name', validators=[DataRequired()])
    submit = SubmitField('Create Table')

class QueryForm(FlaskForm):
    query = TextAreaField('SQL Query', validators=[DataRequired()])
    submit = SubmitField('Execute')

class DatabaseForm(FlaskForm):
    db_name = StringField('Database Name', validators=[DataRequired()])
    submit = SubmitField('Create Database')

class DataForm(FlaskForm):
    data = TextAreaField('Data (JSON format or SQL INSERT)', validators=[DataRequired()])
    submit = SubmitField('Insert Data')

@app.route("/")
def dashboard():
    current_db = session.get('current_db', 'db_manager.db')
    if not os.path.exists(current_db):
        current_db = 'db_manager.db'
        session['current_db'] = current_db
    conn = sqlite3.connect(current_db)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    conn.close()
    dbs = [f for f in os.listdir('.') if f.endswith('.db')]
    return render_template("index.html", tables=tables, dbs=dbs, current_db=current_db, table_form=TableForm(), query_form=QueryForm(), db_form=DatabaseForm(), data_form=DataForm())

@app.route("/create_table", methods=['POST'])
def create_table():
    table_name = request.form.get('table_name')
    column_names = request.form.getlist('column_name[]')
    column_types = request.form.getlist('column_type[]')
    primary_keys = request.form.getlist('primary_key[]')
    not_nulls = request.form.getlist('not_null[]')
    uniques = request.form.getlist('unique[]')
    defaults = request.form.getlist('default[]')

    if not table_name or not column_names:
        flash('Table name and at least one column are required', 'error')
        return redirect(url_for('dashboard'))

    columns = []
    for i, name in enumerate(column_names):
        if not name:
            continue
        col_def = f"{name} {column_types[i]}"
        if str(i) in primary_keys:
            col_def += " PRIMARY KEY"
        if str(i) in not_nulls:
            col_def += " NOT NULL"
        if str(i) in uniques:
            col_def += " UNIQUE"
        if defaults[i]:
            col_def += f" DEFAULT {defaults[i]}"
        columns.append(col_def)

    if not columns:
        flash('At least one valid column is required', 'error')
        return redirect(url_for('dashboard'))

    columns_str = ", ".join(columns)
    current_db = session.get('current_db', 'db_manager.db')
    try:
        conn = sqlite3.connect(current_db)
        cursor = conn.cursor()
        cursor.execute(f"CREATE TABLE {table_name} ({columns_str})")
        conn.commit()
        conn.close()
        flash(f'Table {table_name} created successfully!', 'success')
    except Exception as e:
        flash(f'Error creating table: {str(e)}', 'error')
    return redirect(url_for('dashboard'))

@app.route("/create_database", methods=['POST'])
def create_database():
    form = DatabaseForm()
    if form.validate_on_submit():
        db_name = form.db_name.data
        if not db_name.endswith('.db'):
            db_name += '.db'
        try:
            open(db_name, 'w').close()
            session['current_db'] = db_name
            flash(f'Database {db_name} created successfully!', 'success')
        except Exception as e:
            flash(f'Error creating database: {str(e)}', 'error')
    return redirect(url_for('dashboard'))

@app.route("/switch_database/<db_name>")
def switch_database(db_name):
    if os.path.exists(db_name):
        session['current_db'] = db_name
        flash(f'Switched to database {db_name}', 'success')
    else:
        flash(f'Database {db_name} not found', 'error')
    return redirect(url_for('dashboard'))

@app.route("/drop_database/<db_name>")
def drop_database(db_name):
    if db_name != 'db_manager.db':  # Prevent dropping the default DB
        try:
            os.remove(db_name)
            if session.get('current_db') == db_name:
                session['current_db'] = 'db_manager.db'
            flash(f'Database {db_name} dropped successfully!', 'success')
        except Exception as e:
            flash(f'Error dropping database: {str(e)}', 'error')
    else:
        flash('Cannot drop the default database', 'error')
    return redirect(url_for('dashboard'))

@app.route("/table/<table_name>")
def view_table(table_name):
    current_db = session.get('current_db', 'db_manager.db')
    conn = sqlite3.connect(current_db)
    cursor = conn.cursor()
    try:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        cursor.execute(f"SELECT rowid, * FROM {table_name}")
        data = cursor.fetchall()
        conn.close()
        return render_template("table.html", table_name=table_name, columns=columns, data=data, current_db=current_db)
    except Exception as e:
        conn.close()
        flash(f'Error viewing table: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route("/insert_data/<table_name>", methods=['POST'])
def insert_data(table_name):
    data_values = request.form.getlist('data[]')
    if not data_values:
        flash('No data provided', 'error')
        return redirect(url_for('view_table', table_name=table_name))

    # Format values for SQL
    formatted_values = []
    for value in data_values:
        if value.strip() == '':
            formatted_values.append('NULL')
        else:
            formatted_values.append(f"'{value.replace(chr(39), chr(39) + chr(39))}'")

    values_str = ", ".join(formatted_values)
    current_db = session.get('current_db', 'db_manager.db')
    try:
        conn = sqlite3.connect(current_db)
        cursor = conn.cursor()
        cursor.execute(f"INSERT INTO {table_name} VALUES ({values_str})")
        conn.commit()
        conn.close()
        flash('Data inserted successfully!', 'success')
    except Exception as e:
        flash(f'Error inserting data: {str(e)}', 'error')
    return redirect(url_for('view_table', table_name=table_name))

@app.route("/edit_row/<table_name>/<int:row_id>")
def edit_row(table_name, row_id):
    current_db = session.get('current_db', 'db_manager.db')
    conn = sqlite3.connect(current_db)
    cursor = conn.cursor()
    try:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        cursor.execute(f"SELECT * FROM {table_name} WHERE rowid = ?", (row_id,))
        row = cursor.fetchone()
        conn.close()
        return render_template("edit_row.html", table_name=table_name, columns=columns, row=row, row_id=row_id, current_db=current_db)
    except Exception as e:
        conn.close()
        flash(f'Error loading row: {str(e)}', 'error')
        return redirect(url_for('view_table', table_name=table_name))

@app.route("/update_row/<table_name>/<int:row_id>", methods=['POST'])
def update_row(table_name, row_id):
    data_values = request.form.getlist('data[]')
    if not data_values:
        flash('No data provided', 'error')
        return redirect(url_for('view_table', table_name=table_name))

    # Get column names
    current_db = session.get('current_db', 'db_manager.db')
    conn = sqlite3.connect(current_db)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]

    # Format update query
    set_clause = ", ".join([f"{col} = ?" for col in column_names])
    formatted_values = []
    for value in data_values:
        if value.strip() == '':
            formatted_values.append(None)
        else:
            formatted_values.append(value)

    try:
        cursor.execute(f"UPDATE {table_name} SET {set_clause} WHERE rowid = ?", formatted_values + [row_id])
        conn.commit()
        conn.close()
        flash('Row updated successfully!', 'success')
    except Exception as e:
        conn.close()
        flash(f'Error updating row: {str(e)}', 'error')
    return redirect(url_for('view_table', table_name=table_name))

@app.route("/delete_row/<table_name>/<int:row_id>")
def delete_row(table_name, row_id):
    current_db = session.get('current_db', 'db_manager.db')
    try:
        conn = sqlite3.connect(current_db)
        cursor = conn.cursor()
        cursor.execute(f"DELETE FROM {table_name} WHERE rowid = ?", (row_id,))
        conn.commit()
        conn.close()
        flash('Row deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting row: {str(e)}', 'error')
    return redirect(url_for('view_table', table_name=table_name))

@app.route("/drop_table/<table_name>")
def drop_table(table_name):
    current_db = session.get('current_db', 'db_manager.db')
    try:
        conn = sqlite3.connect(current_db)
        cursor = conn.cursor()
        cursor.execute(f"DROP TABLE {table_name}")
        conn.commit()
        conn.close()
        flash(f'Table {table_name} dropped successfully!', 'success')
    except Exception as e:
        flash(f'Error dropping table: {str(e)}', 'error')
    return redirect(url_for('dashboard'))

@app.route("/get_columns/<table_name>")
def get_columns(table_name):
    current_db = session.get('current_db', 'db_manager.db')
    try:
        conn = sqlite3.connect(current_db)
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        conn.close()
        column_names = [col[1] for col in columns]
        return jsonify(column_names)
    except Exception as e:
        return jsonify([]), 500

@app.route("/build_query", methods=['POST'])
def build_query():
    selected_tables = request.form.getlist('selected_tables')
    selected_columns = request.form.getlist('selected_columns')
    if not selected_tables:
        flash('Please select at least one table.', 'error')
        return redirect(url_for('dashboard'))
    if not selected_columns:
        flash('Please select at least one column.', 'error')
        return redirect(url_for('dashboard'))

    # Parse selected_columns which are in format table.column
    column_parts = [col.split('.') for col in selected_columns]
    columns_str = ', '.join([f"{table}.{col}" for table, col in column_parts])
    tables_str = ', '.join(selected_tables)
    query = f"SELECT {columns_str} FROM {tables_str}"

    current_db = session.get('current_db', 'db_manager.db')
    try:
        conn = sqlite3.connect(current_db)
        cursor = conn.cursor()
        cursor.execute(query)
        column_names = [desc[0] for desc in cursor.description]
        results = cursor.fetchall()
        conn.close()
        return render_template("query_result.html", query=query, results=results, column_names=column_names)
    except Exception as e:
        flash(f'Error executing query: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route("/execute_query", methods=['POST'])
def execute_query():
    form = QueryForm()
    if form.validate_on_submit():
        query = form.query.data
        current_db = session.get('current_db', 'db_manager.db')
        try:
            conn = sqlite3.connect(current_db)
            cursor = conn.cursor()
            cursor.execute(query)
            if query.strip().upper().startswith('SELECT'):
                column_names = [desc[0] for desc in cursor.description]
                results = cursor.fetchall()
                conn.close()
                return render_template("query_result.html", query=query, results=results, column_names=column_names)
            else:
                conn.commit()
                conn.close()
                flash('Query executed successfully!', 'success')
        except Exception as e:
            flash(f'Error executing query: {str(e)}', 'error')
    return redirect(url_for('dashboard'))



if __name__ == '__main__':
    app.run(debug=True)
