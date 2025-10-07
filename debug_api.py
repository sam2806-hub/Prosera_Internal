#!/usr/bin/env python3
"""
Debug script to test the Prosera API call
"""

import requests

def test_api_call():
    """Test the API call to see what's happening"""
    
    url = "https://storeapiq.prosera.io/prosera/v1/orderlist/1"
    headers = {
        'content-type': 'application/json',
        'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    
    print("🔍 Testing Prosera API call...")
    print(f"URL: {url}")
    print(f"Headers: {headers}")
    print("-" * 50)
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Type: {type(data)}")
            print(f"Response Keys: {data.keys() if isinstance(data, dict) else 'Not a dict'}")
            
            if 'data' in data:
                orders = data['data']
                print(f"Orders Type: {type(orders)}")
                print(f"Number of Orders: {len(orders) if orders else 'None or empty'}")
                
                if orders and len(orders) > 0:
                    print(f"First Order Keys: {orders[0].keys()}")
                    print(f"Sample Order: {orders[0]}")
                else:
                    print("No orders found in response")
            else:
                print("No 'data' key in response")
                print(f"Full Response: {data}")
        else:
            print(f"Error Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"Request Error: {e}")
    except Exception as e:
        print(f"Other Error: {e}")

if __name__ == "__main__":
    test_api_call()
