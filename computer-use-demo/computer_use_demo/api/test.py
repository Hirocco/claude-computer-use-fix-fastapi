#!/usr/bin/env python3
"""
Simple test to verify API key works with Anthropic API
"""
import os
from anthropic import Anthropic

# Your API key
api_key = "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"

print("Testing API key...")
print(f"API Key: {api_key[:20]}...")

client = Anthropic(api_key=api_key)

# Test 1: Try Claude 3.5 Haiku (you said this works)
print("\n=== Test 1: Claude 3.5 Haiku ===")
try:
    response = client.messages.create(
        model="claude-3-5-haiku-20241022",
        max_tokens=100,
        messages=[{"role": "user", "content": "Say 'hello' in one word"}]
    )
    print("✅ SUCCESS - Haiku works!")
    print(f"Response: {response}")
except Exception as e:
    print(f"❌ FAILED - {e}")

# Test 2: Try Claude 3.5 Sonnet
print("\n=== Test 2: Claude 3.5 Sonnet (20241022) ===")
try:
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        messages=[{"role": "user", "content": "Say 'hello' in one word"}]
    )
    print("✅ SUCCESS - Sonnet works!")
    print(f"Response: {response}")
except Exception as e:
    print(f"❌ FAILED - {e}")

# Test 3: Try Claude 3.5 Sonnet (older version)
print("\n=== Test 3: Claude 3.5 Sonnet (20240620) ===")
try:
    response = client.messages.create(
        model="claude-3-5-sonnet-20240620",
        max_tokens=100,
        messages=[{"role": "user", "content": "Say 'hello' in one word"}]
    )
    print("✅ SUCCESS - Older Sonnet works!")
    print(f"Response: {response}")
except Exception as e:
    print(f"❌ FAILED - {e}")

# Test 4: Try with BETA API for computer use
print("\n=== Test 4: Claude 3.5 Sonnet with Beta API ===")
try:
    response = client.beta.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        messages=[{"role": "user", "content": "Say 'hello' in one word"}],
        betas=["computer-use-2024-10-22"]
    )
    print("✅ SUCCESS - Sonnet with beta works!")
    print(f"Response: {response}")
except Exception as e:
    print(f"❌ FAILED - {e}")

print("\n=== Testing Complete ===")

# This will show what models you can access
try:
    # Try different models
    for model in ["claude-3-5-sonnet-20241022", "claude-3-5-sonnet-20240620", 
                  "claude-3-5-haiku-20241022", "claude-3-opus-20240229"]:
        try:
            client.messages.create(
                model=model, max_tokens=10,
                messages=[{"role": "user", "content": "hi"}]
            )
            print(f"✅ {model} - ACCESSIBLE")
        except Exception as e:
            print(f"❌ {model} - {str(e)[:50]}")
except Exception as e:
    print(f"Error: {e}")