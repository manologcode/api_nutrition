#!/usr/bin/env python3
"""
Test script for semantic search endpoint in ingredients_initials
Run this after importing BEDCA data to test the search functionality
"""

import requests
import json
import sys
from typing import Optional

# Configuration
API_URL = "http://localhost:8000"
BASE_PATH = "/api/v1/ingredients-initials"


class SemanticSearchTester:
    """Test semantic search functionality"""
    
    def __init__(self, base_url: str = API_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_connection(self) -> bool:
        """Test if API is available"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Cannot connect to API: {e}")
            return False
    
    def semantic_search(
        self,
        query: str,
        limit: int = 5,
        min_similarity: float = 0.5
    ) -> Optional[dict]:
        """Perform semantic search"""
        try:
            response = self.session.post(
                f"{self.base_url}{BASE_PATH}/search/semantic",
                json={
                    "query": query,
                    "limit": limit,
                    "min_similarity": min_similarity
                }
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Search failed: {response.status_code}")
                print(response.text)
                return None
                
        except Exception as e:
            print(f"❌ Error in search: {e}")
            return None
    
    def get_search_stats(self, query: str) -> Optional[dict]:
        """Get search statistics"""
        try:
            response = self.session.get(
                f"{self.base_url}{BASE_PATH}/search/stats",
                params={"query": query}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Failed to get stats: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error getting stats: {e}")
            return None
    
    def get_categories(self) -> Optional[dict]:
        """Get available categories"""
        try:
            response = self.session.get(
                f"{self.base_url}{BASE_PATH}/search/categories"
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Failed to get categories: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error getting categories: {e}")
            return None
    
    def list_ingredients(self, category: Optional[str] = None, limit: int = 5) -> Optional[list]:
        """List ingredients"""
        try:
            params = {"limit": limit}
            if category:
                params["category"] = category
                
            response = self.session.get(
                f"{self.base_url}{BASE_PATH}",
                params=params
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Failed to list ingredients: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error listing ingredients: {e}")
            return None
    
    def print_search_results(self, results: dict):
        """Pretty print search results"""
        print(f"\n{'='*70}")
        print(f"Query: '{results['query']}'")
        print(f"Results: {results['results_count']}/{results['total_available']} found")
        print(f"{'='*70}")
        
        for i, item in enumerate(results['results'], 1):
            print(f"\n{i}. {item['name']}")
            print(f"   Similarity: {item['similarity']:.1%}")
            print(f"   Category: {item['category']}")
            print(f"   Calories: {item['calories_per_100g']:.1f} kcal/100g")
            print(f"   Nutrients: P{item['proteins_per_100g']:.1f}g | "
                  f"F{item['fats_per_100g']:.1f}g | C{item['carbs_per_100g']:.1f}g")
            if item['code_origin']:
                print(f"   Code: {item['code_origin']}")
    
    def run_tests(self):
        """Run a series of test searches"""
        print("\n" + "="*70)
        print("SEMANTIC SEARCH API - TEST SUITE")
        print("="*70)
        
        # 1. Check connection
        print("\n1. Checking API connection...")
        if not self.test_connection():
            print("❌ API is not available. Make sure it's running at", API_URL)
            sys.exit(1)
        print("✅ API connection successful")
        
        # 2. Get categories
        print("\n2. Available categories:")
        categories = self.get_categories()
        if categories:
            print(f"   Total: {categories['total_categories']} categories")
            for cat in categories['categories'][:5]:
                print(f"   - {cat['name']}: {cat['count']} ingredients")
            if len(categories['categories']) > 5:
                print(f"   ... and {len(categories['categories']) - 5} more")
        
        # 3. Test searches
        test_queries = [
            ("Pollo", 0.6),
            ("Arroz blanco", 0.5),
            ("Verduras frescas", 0.5),
            ("Pescado", 0.6),
            ("Leche", 0.6),
        ]
        
        print("\n3. Running semantic searches:")
        for query, min_sim in test_queries:
            print(f"\n   Searching for: '{query}' (min_similarity={min_sim})")
            
            # Get stats
            stats = self.get_search_stats(query)
            if stats:
                print(f"   Stats: {stats['results_found']} results above threshold, "
                      f"avg similarity: {stats['avg_similarity']:.2f}")
            
            # Do search
            results = self.semantic_search(query, limit=3, min_similarity=min_sim)
            if results and results['results_count'] > 0:
                print(f"   ✅ Found {results['results_count']} results")
                for item in results['results']:
                    print(f"      - {item['name']}: {item['similarity']:.1%}")
            else:
                print(f"   ⚠️  No results found")
        
        # 4. Example use cases
        print("\n4. Example Use Cases:")
        
        print("\n   a) Finding healthy protein alternatives:")
        results = self.semantic_search("Pollo sin grasa", limit=5, min_similarity=0.6)
        if results and results['results_count'] > 0:
            self.print_search_results(results)
        
        print("\n   b) Finding substitutes for a specific ingredient:")
        results = self.semantic_search("Arroz integral", limit=5, min_similarity=0.55)
        if results and results['results_count'] > 0:
            self.print_search_results(results)
        
        print("\n   c) Exploring a category:")
        ingredients = self.list_ingredients(category="Cárnicos y derivados", limit=3)
        if ingredients:
            print(f"   Cárnicos y derivados (sample):")
            for ing in ingredients:
                print(f"      - {ing['name']}: {ing['calories_per_100g']:.0f} kcal/100g")
        
        print("\n" + "="*70)
        print("✅ TEST SUITE COMPLETED")
        print("="*70)


def main():
    """Main entry point"""
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║     SEMANTIC SEARCH API - Ingredients Initials Test Suite        ║
║                                                                   ║
║  This script tests the semantic search functionality for the     ║
║  ingredients_initials table using local embeddings.              ║
╚═══════════════════════════════════════════════════════════════════╝
    """)
    
    # Check if API URL is provided
    api_url = API_URL
    if len(sys.argv) > 1:
        api_url = sys.argv[1]
    
    print(f"Testing API at: {api_url}")
    
    # Run tests
    tester = SemanticSearchTester(api_url)
    tester.run_tests()


if __name__ == "__main__":
    main()
