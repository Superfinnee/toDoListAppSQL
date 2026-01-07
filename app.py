import sqlite3
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'AP_Fp3279Fp'

PRIORITIES = ["High", "Medium", "Low"]
#toDoList = []
isSorted = False
priorityOrderHighToLow = {"High": 1, "Medium": 2, "Low": 3}
priorityOrderLowToHigh = {"Low": 1, "Medium": 2, "High": 3}
edit_Index = None

def initDB():
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS toDoListItems(
        itemNumber INTEGER PRIMARY KEY AUTOINCREMENT,
        item TEXT NOT NULL,
        priority TEXT NOT NULL,
        userID INTEGER NOT NULL,
        FOREIGN KEY (userID) REFERENCES users(id)
    )
    ''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )             
    ''')
    conn.commit()
    conn.close()
    
initDB()

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashedPassword = generate_password_hash(password)
        conn = sqlite3.connect('toDoList.db')
        cursor = conn.cursor()
        #Check if username already exists
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
        userExists = cursor.fetchone()[0] > 0
        
        if userExists:
            flash("Username already exists.", 'error')
        else:
            #Insert new user
            cursor.execute('INSERT INTO users (username, password) values (?, ?)', (username, hashedPassword))
            conn.commit()
            flash("Registration successful! Please log in", "success")
            conn.close()
            return redirect('/login')
        
        conn.close()
    return render_template('register.html')

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('toDoList.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        print(user)
        conn.close()
        if user and check_password_hash(user[2], password):
            session['userID'] = user[0]
            session['username'] = user[1]
            flash('Login successful!', 'success')
            return redirect('/')
        flash ("Invalid username or password", "error")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out", 'success')
    return redirect('/login')

@app.route("/")
def index():
    if 'userID' not in session:
        return redirect('/login')
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM toDoListItems WHERE userID = ? ORDER BY itemNumber ASC", (session['userID'],))
    toDoList = cursor.fetchall()
    cursor.execute("SELECT username FROM users WHERE id = ?", (session['userID'],))
    username = cursor.fetchone()
    print(username)
    username = username[0]
    conn.close()
    return render_template("index.html", priorities=PRIORITIES, toDoList = toDoList, username = username)

@app.route("/updateList", methods=["POST"])
def updateList():
    if 'userID' not in session:
        flash("Please log in to add items", "error")
        return redirect("/login")
    item = request.form.get("item")
    priority = request.form.get("priority")
    #index = len(toDoList) + 1
    #toDoList.append({"item": item, "priority": priority})
    userID = session.get('userID')
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO toDoListItems (item, priority, userID) VALUES (?, ?, ?)", (item, priority, userID))
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/editItem", methods=["POST"])
def editItem():
    #global editIndex
    editID = int(request.form.get("edit"))
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM toDoListItems")
    toDoList = cursor.fetchall()
    conn.close()
    return render_template("index.html", priorities=PRIORITIES, toDoList=toDoList, editIndex=editID)

@app.route("/saveItem", methods=["POST"])
def saveItem():
    #global edit_Index
    #recordIndex = int(request.form.get("editIndex"))
    itemID = request.form.get("editIndex")
    newItem = request.form.get("newItem")
    newPriority = request.form.get("newPriority")
    
    #toDoList[recordIndex]["item"] = newItem
    #toDoList[recordIndex]["priority"] = newPriority
    
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE toDoListItems SET item = ?, priority = ? WHERE itemNumber = ?",
        (newItem, newPriority, itemID)
    )
    conn.commit()
    conn.close()
    
    #edit_Index = None
    return redirect("/")

@app.route("/delete_item", methods=["POST"])
def delete_item():
    #recordIndex = int(request.form.get("delete"))
    #toDoList.pop(recordIndex)
    
    itemID = request.form.get("delete")
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM toDoListItems WHERE itemNumber = ?", (itemID))
    conn.commit()
    conn.close()
        
    return redirect("/")

@app.route('/sort')
def sort():
    global isSorted
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    if isSorted:
        isSorted = False
        #sortedlist = sorted(toDoList, key=lambda x: priorityOrderHighToLow[x["priority"]])
        cursor.execute('''SELECT * FROM toDoListItems ORDER BY CASE priority
            WHEN 'High' THEN 1
            WHEN 'Medium' THEN 2
            WHEN 'Low' THEN 3     
            END                  
        ''')
    else:
        isSorted = True
        #sortedlist = sorted(toDoList, key=lambda x: priorityOrderLowToHigh[x["priority"]])
        cursor.execute('''SELECT * FROM toDoListItems ORDER BY CASE priority
            WHEN 'Low' THEN 1
            WHEN 'Medium' THEN 2
            WHEN 'High' THEN 3     
            END                  
        ''')
    
    sortedList = cursor.fetchall()
    conn.close()
    return render_template("index.html", toDoList = sortedList, priorities=PRIORITIES)

if __name__ == "__main__":
    app.run(debug=True)
