from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, abort, fields, marshal_with

# Initialize the Flask application
app = Flask(__name__)

# Configure the database URI for SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///george_api.db'
db = SQLAlchemy(app)  # Initialize SQLAlchemy with the Flask app
api = Api(app)  # Initialize Flask-RESTful API

# Define the UserModel class, which represents the users table in the database
class UserModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)  # Primary key
    name = db.Column(db.String(80), unique=True, nullable=False)  # User name
    email = db.Column(db.String(120), unique=True, nullable=False)  # User email

    def __repr__(self):
        return f'User(name={self.name}, email={self.email})'  # String representation of the user

# Set up argument parsing for incoming requests
user_args = reqparse.RequestParser()
user_args.add_argument("name", type=str, help="The name cannot be blank", required=True)  # Name argument
user_args.add_argument("email", type=str, help="The email cannot be blank", required=True)  # Email argument

# Fields for marshalling the user data in responses
userFields = {
    'id': fields.Integer,
    'name': fields.String,
    'email': fields.String
}

# Resource for handling multiple users (GET for all users, POST for creating a new user)
class Users(Resource):
    @marshal_with(userFields)  # Specify how to marshal the response
    def get(self):
        users = UserModel.query.all()  # Query all users from the database
        return users  # Return the list of users
    
    @marshal_with(userFields)  # Specify how to marshal the response
    def post(self):
        args = user_args.parse_args()  # Parse incoming request arguments
        user = UserModel(name=args['name'], email=args['email'])  # Create a new user instance
        db.session.add(user)  # Add the user to the session
        db.session.commit()  # Commit the session to save the user to the database
        return user, 201  # Return the created user and a 201 status code

# Resource for handling a single user (GET, PATCH, DELETE by ID)
class User(Resource):
    @marshal_with(userFields)  # Specify how to marshal the response
    def get(self, id):
        user = UserModel.query.filter_by(id=id).first()  # Query user by ID
        if not user:
            abort(404, message="Could not find user with that id")  # Abort if user not found
        return user  # Return the found user 
    
    @marshal_with(userFields)  # Specify how to marshal the response
    def patch(self, id):
        args = user_args.parse_args()  # Parse incoming request arguments
        user = UserModel.query.filter_by(id=id).first()  # Query user by ID
        if not user:
            abort(404, message="Could not find user with that id")  # Abort if user not found
        # Update user attributes if provided, otherwise keep existing values
        user.name = args['name'] if args['name'] else user.name
        user.email = args['email'] if args['email'] else user.email
        return user  # Return the updated user 
    
    @marshal_with(userFields)  # Specify how to marshal the response
    def delete(self, id):
        user = UserModel.query.filter_by(id=id).first()  # Query user by ID
        if not user:
            abort(404, message="Could not find user with that id")  # Abort if user not found
        db.session.delete(user)  # Delete the user from the session
        db.session.commit()  # Commit the session to apply the deletion
        return user, 204  # Return the deleted user and a 204 status code

# Add resources to the API with their corresponding routes
api.add_resource(Users, '/api/users/')  # Route for multiple users
api.add_resource(User, '/api/users/<int:id>')  # Route for a single user by ID

# Define the home route
@app.route('/')
def home():
    return "Welcome to the Home Page of George's API project!"  # Welcome message

# Run the application in debug mode
if __name__ == '__main__':
    app.run(debug=True)