import traceback
import os
from flask import Flask, request, jsonify
import functions_framework

from database import get_database
db = get_database()

# Create Flask app for Cloud Run
app = Flask(__name__)

@functions_framework.http
def join_wishlist(request):
    try:
        if request.method == 'POST':
            data = request.get_json(silent=True)
            if data and 'email' in data:
                email = data['email']
                feature_requested = data.get('feature_requested', 'No feature specified')
                success = db.insert_record(email, feature_requested)
                if success:
                    return {'status': 'success', 'message': 'You have been added to the wishlist!'}, 200
                else:
                    return {'status': 'error', 'message': 'Failed to add to wishlist'}, 500
            else:
                return {'status': 'error', 'message': 'No email provided'}, 400
        else:
            return {'status': 'error', 'message': 'Invalid request method'}, 405
    except Exception as e:
        traceback.print_exc()
        return {'status': 'error', 'message': f'An error occurred: {str(e)}'}, 500

@app.route('/join_wishlist', methods=['POST', 'GET'])
@app.route('/', methods=['POST', 'GET'])
def handle_request():
    response, status_code = join_wishlist(request)
    return jsonify(response), status_code

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)