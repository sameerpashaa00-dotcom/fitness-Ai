from flask import Flask, render_template, request, redirect, session
import pandas as pd
import sqlite3
from sklearn.tree import DecisionTreeClassifier

app = Flask(__name__)
app.secret_key = "fitness_secret"


# ---------------- LOAD ML DATASET ----------------

data = pd.read_csv("muscle_dataset.csv")

X = data[['pain','swelling','fatigue','movement']]
y = data['injury']

model = DecisionTreeClassifier()
model.fit(X, y)


# ---------------- HOME ----------------

@app.route('/')
def home():

    if 'user' not in session:
        return redirect('/login')

    return render_template('index.html')

# ---------------- REGISTER ----------------

@app.route('/register', methods=['GET','POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect("fitness.db")
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
        name TEXT,
        email TEXT,
        password TEXT
        )
        """)

        cursor.execute(
        "INSERT INTO users VALUES (?,?,?)",
        (name,email,password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")




# ---------------- LOGIN ----------------

@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('fitness.db')
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:
            session['user'] = email
            return redirect('/')
        else:
            return "Invalid login"

    return render_template('login.html')


# ---------------- BMI ----------------

@app.route('/bmi', methods=['GET','POST'])
def bmi():

    result = None
    category = None
    advice = None
    ideal_min = None
    ideal_max = None
    bmi_pos = 0

    if request.method == 'POST':

        weight = float(request.form['weight'])
        height = float(request.form['height'])/100

        bmi = weight/(height**2)

        # Category
        if bmi < 18.5:
            category = "Underweight"
            advice = "Increase calorie intake and focus on strength training."

        elif bmi < 25:
            category = "Normal"
            advice = "Maintain a balanced diet and regular exercise."

        elif bmi < 30:
            category = "Overweight"
            advice = "Reduce sugar intake and increase cardio workouts."

        else:
            category = "Obese"
            advice = "Follow a structured diet plan and consult a doctor."

        # Ideal weight range
        ideal_min = round(18.5 * (height**2),1)
        ideal_max = round(24.9 * (height**2),1)

        result = round(bmi,2)

        # Gauge position (0–40 BMI scale)
        bmi_pos = min((bmi / 40) * 100, 100)

    return render_template(
        "bmi.html",
        result=result,
        category=category,
        advice=advice,
        ideal_min=ideal_min,
        ideal_max=ideal_max,
        bmi_pos=bmi_pos
    )
# ---------------- DIET ----------------

@app.route('/diet', methods=['GET','POST'])
def diet():

    result = None

    if request.method == 'POST':

        weight = float(request.form['weight'])
        height = float(request.form['height'])
        age = int(request.form['age'])

        goal = request.form['goal']
        diet_type = request.form['diet_type']
        supplement = request.form['supplement']

        bmr = 10*weight + 6.25*height - 5*age + 5
        maintenance = bmr * 1.2

        if goal == "loss":
            calories = maintenance - 500
        elif goal == "gain":
            calories = maintenance + 500
        else:
            calories = maintenance

        calories = int(calories)

        breakfast = int(calories * 0.25)
        lunch = int(calories * 0.35)
        dinner = int(calories * 0.30)
        snacks = int(calories * 0.10)

        protein = int(calories * 0.30 / 4)
        carbs = int(calories * 0.40 / 4)
        fats = int(calories * 0.30 / 9)

        water = round(weight * 0.035,2)

        veg_meals = {
            "breakfast":["Oats with milk","Peanut butter toast","Fruit smoothie"],
            "lunch":["Brown rice + lentils","Vegetable curry + chapati","Paneer salad"],
            "dinner":["Quinoa + vegetables","Tofu stir fry","Vegetable soup"],
            "snacks":["Nuts","Greek yogurt","Protein smoothie"]
        }

        nonveg_meals = {
            "breakfast":["Egg omelette","Protein oatmeal","Banana smoothie"],
            "lunch":["Grilled chicken + rice","Fish + vegetables","Chicken salad"],
            "dinner":["Chicken soup","Grilled fish","Turkey sandwich"],
            "snacks":["Boiled eggs","Protein shake","Nuts"]
        }

        meals = veg_meals if diet_type == "veg" else nonveg_meals

        general_foods = {
            "breakfast":[
                "Any whole grain (oats, cereal, whole wheat bread)",
                "Any fruit (banana, apple, berries)",
                "Any protein source (eggs, yogurt, milk)"
            ],
            "lunch":[
                "Any lean protein (chicken, tofu, lentils)",
                "Any complex carb (rice, quinoa, roti)",
                "Any vegetables"
            ],
            "dinner":[
                "Light protein meal (fish, paneer, tofu)",
                "Salad or vegetables",
                "Whole grain option"
            ],
            "snacks":[
                "Nuts or seeds",
                "Fruit",
                "Yogurt or smoothie"
            ]
        }

        supplement_plan = []

        if supplement == "protein":
            supplement_plan.append("Take whey protein after workout")

        elif supplement == "creatine":
            supplement_plan.append("Take 5g creatine daily with water")

        elif supplement == "both":
            supplement_plan.append("Take whey protein after workout")
            supplement_plan.append("Take 5g creatine daily")

        result = {
            "calories": calories,
            "breakfast": breakfast,
            "lunch": lunch,
            "dinner": dinner,
            "snacks": snacks,
            "protein": protein,
            "carbs": carbs,
            "fats": fats,
            "water": water,
            "meals": meals,
            "general": general_foods,
            "supplements": supplement_plan
        }

    return render_template("diet.html", result=result)

# ---------------- WORKOUT ----------------
@app.route('/workout', methods=['GET','POST'])
def workout():

    if 'user' not in session:
        return redirect('/login')

    images = []
    day = None
    muscle = None

    if request.method == 'POST':

        day = request.form['day']

        # DAY → MUSCLE SPLIT
        workout_plan = {
            "monday": "Chest",
            "tuesday": "Back",
            "wednesday": "Legs + Abs",
            "thursday": "Shoulders",
            "friday": "Biceps + Triceps",
            "saturday": "Cardio",
            "sunday": "Abs"
        }

        muscle = workout_plan.get(day)

        # MUSCLE → IMAGES
        images_map = {
            "Chest": ["Chest/C1.jpg", "Chest/C2.jpg","Chest/C3.jpg","Chest/C4.jpg","Chest/C5.jpg"],
            "Back": ["Back/B1.jpeg", "Back/B2.jpg","Back/B3.jpg","Back/B4.jpg"],
            "Triceps": ["Triceps/T1.jpg", "Triceps/T2.jpg"],
            "Legs": ["Legs/L1.jpg", "Legs/L2.jpg","Legs/L3.jpg","Legs/L4.jpg"],
            "Shoulders": ["Shoulders/S1.jpg", "Shoulders/S2.jpg","Shoulders/S3.jpg","Shoulders/S4.jpg"],
            "Biceps": ["Biceps/B1.jpg", "Biceps/B2.jpg","Biceps/B3.jpg"],
            "Abs": ["Abs/A1.jpg", "Abs/A2.jpg","Abs/A3.jpg"],
            "Cardio": ["Cardio/C1.jpg", "Cardio/C2.jpg"]
        }

        # HANDLE MULTIPLE MUSCLES
        images = []

        if muscle:
            parts = muscle.split(" + ")   # split multiple muscles
            for m in parts:
                images.extend(images_map.get(m, []))

    return render_template("workout.html", images=images, day=day, muscle=muscle)

# ---------------- CALORIE ----------------

@app.route('/calorie', methods=['GET','POST'])
def calorie():

    result = None

    if request.method == 'POST':

        weight = float(request.form['weight'])
        height = float(request.form['height'])
        age = int(request.form['age'])
        goal = request.form['goal']

        height_m = height / 100

        # BMI
        bmi = weight / (height_m ** 2)

        if bmi < 18.5:
            category = "Underweight"
        elif bmi < 25:
            category = "Normal"
        elif bmi < 30:
            category = "Overweight"
        else:
            category = "Obese"

        # BMI scale position (0–40 range)
        bmi_pos = min((bmi / 40) * 100, 100)

        # BMR
        bmr = 10*weight + 6.25*height - 5*age + 5
        maintenance = bmr * 1.2

        if goal == "loss":
            target = maintenance - 500
        elif goal == "gain":
            target = maintenance + 500
        else:
            target = maintenance

        minimum = target - 200
        maximum = target + 200

        position = ((target - minimum) / (maximum - minimum)) * 100

        result = {
            "bmi": round(bmi,2),
            "category": category,
            "pos": position,
            "bmi_pos": bmi_pos,
            "target": round(target)
        }

    return render_template("calorie.html", result=result)

# ---------------- INJURY PREDICTION ----------------

@app.route('/injury', methods=['GET','POST'])
def injury():

    result = None

    if request.method == 'POST':

        body_part = request.form['body_part']
        pain = int(request.form['pain'])
        swelling = int(request.form['swelling'])
        fatigue = int(request.form['fatigue'])
        movement = int(request.form['movement'])

        # ML Prediction
        prediction = model.predict([[pain, swelling, fatigue, movement]])[0]

        # Prediction confidence
        confidence = max(model.predict_proba([[pain, swelling, fatigue, movement]])[0]) * 100

        # Risk score
        risk_score = (pain*25 + swelling*25 + fatigue*25 + movement*25) / 4

        # Severity classification
        total = pain + swelling + fatigue + movement

        if total <= 4:
            severity = "Mild"
            recovery = "3–5 days"
            risk_level = "Low"

        elif total <= 7:
            severity = "Moderate"
            recovery = "1–2 weeks"
            risk_level = "Moderate"

        else:
            severity = "Severe"
            recovery = "3–6 weeks"
            risk_level = "High"

        # First Aid
        advice = [
        "Rest the injured muscle",
        "Apply ice for 15–20 minutes",
        "Use compression bandage",
        "Elevate the injured area"
        ]

        # Prevention
        prevention = [
        "Warm up before workouts",
        "Stretch muscles regularly",
        "Avoid sudden heavy lifting",
        "Maintain correct posture"
        ]

        # Recovery exercises
        exercises = [
        "Light stretching",
        "Resistance band training",
        "Low intensity physiotherapy exercises"
        ]

        # Activity restrictions
        avoid = [
        "Running or sprinting",
        "Heavy lifting",
        "Jump training",
        "Sudden twisting movements"
        ]

        result = {
        "body_part": body_part,
        "injury": prediction,
        "severity": severity,
        "recovery": recovery,
        "risk_score": round(risk_score,1),
        "risk_level": risk_level,
        "confidence": round(confidence,1),
        "advice": advice,
        "prevention": prevention,
        "exercises": exercises,
        "avoid": avoid
        }

    return render_template("injury.html", result=result)
# ---------------- PROGRESS TRACKER ----------------

@app.route('/progress', methods=['GET','POST'])
def progress():

    if 'user' not in session:
        return redirect('/login')

    email = session['user']

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS progress(
        email TEXT,
        date TEXT,
        weight REAL
    )
    """)

    if request.method == 'POST':

        weight = request.form['weight']
        date = request.form['date']

        cursor.execute(
            "INSERT INTO progress VALUES (?,?,?)",
            (email,date,weight)
        )

        conn.commit()

    # Fetch only this user's records
    cursor.execute(
        "SELECT date,weight FROM progress WHERE email=? ORDER BY date DESC",
        (email,)
    )

    records = cursor.fetchall()

    conn.close()

    return render_template("progress.html", records=records)


 # ---------------- LOGOUT ----------------

@app.route('/logout')
def logout():

    session.pop('user', None)

    return render_template("logout.html")

    # ---------------- RUN SERVER ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

