import requests

def fetch_drug_data(drug_name):
    # This public endpoint queries the official US FDA database for matching drug labels
    url = f"https://api.fda.gov/drug/label.json?search=openfda.brand_name:{drug_name}+openfda.generic_name:{drug_name}&limit=1"
    
    print(f"Connecting to live medical database for: {drug_name}...")
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        results = data.get('results', [{}])[0]
        
        # Pulling specific, critical clinical data safely
        brand = results.get('openfda', {}).get('brand_name', [drug_name])[0]
        purpose = results.get('purpose', ['No purpose section found'])[0]
        adverse_effects = results.get('adverse_reactions', ['No side effects section found'])[0]
        
        print("\n=== SUCCESS: DATA RETRIEVED ===")
        print(f"Official Name: {brand.upper()}")
        print(f"Clinical Purpose: {purpose[:300]}...")
        print(f"Key Side Effects: {adverse_effects[:300]}...\n")
    else:
        print(f"\n❌ Error: Could not find '{drug_name}' or server is unreachable. Status Code: {response.status_code}")

# Run the test check
fetch_drug_data("Ibuprofen")