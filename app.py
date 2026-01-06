import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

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
        priority TEXT NOT NULL
    )
    ''')
    conn.commit()
    conn.close()
    
initDB()

@app.route("/")
def index():
    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM toDoListItems ORDER BY itemNumber ASC")
    toDoList = cursor.fetchall()
    conn.close()
    
    return render_template("index.html", priorities=PRIORITIES, toDoList = toDoList)

@app.route("/updateList", methods=["POST"])
def updateList():
    item = request.form.get("item")
    priority = request.form.get("priority")
    #index = len(toDoList) + 1
    #toDoList.append({"item": item, "priority": priority})

    conn = sqlite3.connect('toDoList.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO toDoListItems (item, priority) VALUES (?, ?)", (item, priority))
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
