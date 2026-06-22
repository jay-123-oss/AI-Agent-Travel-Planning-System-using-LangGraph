
# Example free API usage
# - AviationStack


# create api key
# https://aviationstack.com/ 
# pip install requests


    
import os
import requests
from dotenv import load_dotenv
import time
from requests.exceptions import ConnectionError, Timeout, RequestException

load_dotenv()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")


def search_flights(query, max_retries=3, timeout=30):
    """
    Search flights using AviationStack API with retry logic and timeout handling.
    
    Args:
        query: Search query string (currently not used by AviationStack free tier)
        max_retries: Number of retry attempts (default: 3)
        timeout: Request timeout in seconds (default: 30)
    
    Returns:
        Formatted flight results string
    """
    url = "http://api.aviationstack.com/v1/flights"

    params = {
        "access_key": API_KEY,
        "limit": 5
    }
    
    last_error = None
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()  # Raise exception for bad status codes
            
            data = response.json()

            flights = []

            if "data" in data:
                for flight in data["data"][:5]:
                    airline = flight.get("airline", {}).get("name", "Unknown")
                    departure = flight.get("departure", {}).get("airport", "Unknown")
                    arrival = flight.get("arrival", {}).get("airport", "Unknown")
                    status = flight.get("flight_status", "Unknown")

                    flights.append(
                        f"""
Airline: {airline}
Departure: {departure}
Arrival: {arrival}
Status: {status}
"""
                    )

            return "\n".join(flights) if flights else "No flights available at this time."
            
        except (ConnectionError, Timeout, RequestException) as e:
            last_error = e
            if attempt < max_retries - 1:
                # Exponential backoff: 1s, 2s, 4s
                wait_time = 2 ** attempt
                print(f"Flight API error (attempt {attempt + 1}/{max_retries}): {str(e)}")
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print(f"Flight API failed after {max_retries} attempts")
        
        except Exception as e:
            # For unexpected errors, return a helpful message
            return f"Error searching flights: {str(e)}. Please try again."
    
    # All retries failed
    return f"Unable to fetch flight results after {max_retries} attempts. The flight service may be temporarily unavailable. Error: {str(last_error)}"