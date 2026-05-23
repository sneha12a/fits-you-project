from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_pymongo import PyMongo
from serpapi import GoogleSearch
import bcrypt
import pandas as pd
import joblib

# FLASK

app = Flask(__name__)

CORS(app)

# MONGODB

app.config["MONGO_URI"] = "mongodb://localhost:27017/fitsyou"

mongo = PyMongo(app)

# API KEY

API_KEY = "2bf3ab6fc1952299ae155dbb463fce9fc598d486cb649c535767e66ede01906a"

# MODEL

model = joblib.load("body_type_model.pkl")

# BODY TYPE PREDICTION

def predict_body_type(shoulder, bust, waist, hip):

    data = pd.DataFrame([[

        float(shoulder),
        float(bust),
        float(waist),
        float(hip)

    ]],

    columns=[

        "ShoulderWidth",
        "ChestWidth",
        "Waist",
        "Hips"

    ])

    prediction = model.predict(data)

    return prediction[0]

# RECOMMENDATIONS

recommendations = {

"pear":[

"Structured Jackets",
"Slim Fit Shirts",
"Straight Jeans",
"Dark Trousers",
"Layered Outfits"

],

"apple":[

"V-Neck T-Shirts",
"Straight Pants",
"Relaxed Fit Shirts",
"Long Jackets",
"Minimal Layering"

],

"hourglass":[

"Tailored Blazers",
"Fitted Shirts",
"Slim Fit Jeans",
"Body Fit T-Shirts",
"Formal Trousers"

],

"rectangle":[

"Oversized T-Shirts",
"Cargo Pants",
"Hoodies",
"Layered Jackets",
"Slim Jeans"

],

"inverted-triangle":[

"Relaxed Fit Shirts",
"Straight Pants",
"Wide Bottom Wear",
"Minimal Shoulder Jackets",
"Loose T-Shirts"

]

}

# SIGNUP

@app.route("/signup", methods=["POST"])

def signup():

    try:

        data = request.json

        existing_user = mongo.db.users.find_one({

            "email": data["email"]

        })

        if existing_user:

            return jsonify({

                "message":"Email already exists"

            }),400

        hashed_password = bcrypt.hashpw(

            data["password"].encode("utf-8"),

            bcrypt.gensalt()

        )

        mongo.db.users.insert_one({

            "name":data["name"],

            "email":data["email"],

            "password":hashed_password,

            "gender":"",

            "dob":"",

            "bodytype":""

        })

        return jsonify({

            "message":"Signup successful"

        })

    except Exception as e:

        return jsonify({

            "message":str(e)

        }),500

# LOGIN

@app.route("/login", methods=["POST"])

def login():

    try:

        data = request.json

        user = mongo.db.users.find_one({

            "email":data["email"]

        })

        if not user:

            return jsonify({

                "message":"Invalid email"

            }),401

        if not bcrypt.checkpw(

            data["password"].encode("utf-8"),

            user["password"]

        ):

            return jsonify({

                "message":"Invalid password"

            }),401

        return jsonify({

            "message":"Login successful",

            "name":user.get("name",""),

            "gender":user.get("gender",""),

            "bodytype":user.get("bodytype","")

        })

    except Exception as e:

        return jsonify({

            "message":str(e)

        }),500

# DETECT BODY TYPE

@app.route("/detect", methods=["POST"])

def detect():

    try:

        data = request.json

        body_type = predict_body_type(

            data["shoulder"],
            data["bust"],
            data["waist"],
            data["hip"]

        )

        mongo.db.users.update_one(

            {

                "email":data["email"]

            },

            {

                "$set":{

                    "bodytype":body_type

                }

            }

        )

        return jsonify({

            "body_type":body_type

        })

    except Exception as e:

        return jsonify({

            "message":str(e)

        }),500

# PRODUCTS

@app.route("/products/<gender>/<body_type>")

def get_products(gender, body_type):

    try:

        gender = gender.lower()

        body_type = body_type.lower()

        query_map = {

            "male": {

                "pear":
                "mens slim fit shirts jackets jeans",

                "apple":
                "mens v neck tshirts straight pants",

                "hourglass":
                "mens blazers slim fit jeans",

                "rectangle":
                "mens oversized hoodies cargo pants",

                "inverted-triangle":
                "mens relaxed fit shirts"

            },

            "female": {

                "pear":
                "women a line dresses tops jeans",

                "apple":
                "women empire waist dresses flowy tops",

                "hourglass":
                "women bodycon dresses high waist jeans",

                "rectangle":
                "women peplum tops skinny jeans",

                "inverted-triangle":
                "women wide leg pants v neck dresses"

            }

        }

        query = query_map.get(

            gender,{}

        ).get(

            body_type,

            "fashion clothes"

        )

        params = {

            "engine":"google_shopping",

            "q":query,

            "google_domain":"google.co.in",

            "gl":"in",

            "hl":"en",

            "api_key":API_KEY,

            "num":"20"

        }

        search = GoogleSearch(params)

        results = search.get_dict()

        print(results)

        shopping_results = results.get(

            "shopping_results",[]

        )

        products = []

        for item in shopping_results:

            # Try multiple possible link fields from SerpAPI response
            link = (
                item.get("link")
                or item.get("product_link")
                or item.get("serpapi_product_api")
                or ""
            )

            products.append({

                "title":
                item.get("title","No Title"),

                "price":
                item.get("price","View Product"),

                "image":
                item.get("thumbnail",""),

                "link": link

            })

        return jsonify(products)

    except Exception as e:

        print(e)

        return jsonify([])

# ROOT

@app.route("/")

def home():

    return "FitsYou Backend Running"

# RUN

if __name__ == "__main__":

    app.run(debug=True)



