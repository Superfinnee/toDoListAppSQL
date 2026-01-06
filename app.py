from flask import Flask, render_template, request, redirect

app = Flask(__name__)

PRIORITIES = ["High", "Medium", "Low"]
toDoList = []
isSorted = False
priorityOrderHighToLow = {"High": 1, "Medium": 2, "Low": 3}
priorityOrderLowToHigh = {"Low": 1, "Medium": 2, "High": 3}
edit_Index = None

@app.route("/")
def index():
    return render_template("index.html", priorities=PRIORITIES, toDoList = toDoList, editIndex = edit_Index)

@app.route("/updateList", methods=["POST"])
def updateList():
    item = request.form.get("item")
    priority = request.form.get("priority")
    index = len(toDoList) + 1
    toDoList.append({"item": item, "priority": priority})

    return redirect("/")

@app.route("/editItem", methods=["POST"])
def editItem():
    global edit_Index
    edit_Index = int(request.form.get("edit"))
    return redirect("/")

@app.route("/saveItem", methods=["POST"])
def saveItem():
    global edit_Index
    recordIndex = int(request.form.get("editIndex"))
    newItem = request.form.get("newItem")
    newPriority = request.form.get("newPriority")
    
    toDoList[recordIndex]["item"] = newItem
    toDoList[recordIndex]["priority"] = newPriority
    
    edit_Index = None
    return redirect("/")

@app.route("/delete_item", methods=["POST"])
def delete_item():
    recordIndex = int(request.form.get("delete"))
    toDoList.pop(recordIndex)
    
        
    return redirect("/")

@app.route('/sort')
def sort():
    global isSorted
    if isSorted:
        isSorted = False
        sortedlist = sorted(toDoList, key=lambda x: priorityOrderHighToLow[x["priority"]])
    else:
        isSorted = True
        sortedlist = sorted(toDoList, key=lambda x: priorityOrderLowToHigh[x["priority"]])
    return render_template("index.html", toDoList = sortedlist, priorities=PRIORITIES)

if __name__ == "__main__":
    app.run(debug=True)
