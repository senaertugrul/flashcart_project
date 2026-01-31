import streamlit as st
import pandas as pd
import json
import time
import sys

# Page config
st.set_page_config(page_title="FlashCart Pro", layout="wide")

st.title("⚡ FlashCart Pro: NoSQL Key-Value Store")
st.subheader("High-performance In-Memory Session Manager")

# Step A: Initialize Key-Value Store in session state
if 'kv_store' not in st.session_state:
    st.session_state.kv_store = {}

# Layout: Form and Search
col1, col2 = st.columns(2)

with col1:
    st.header("SET: Save Session")
    with st.form("set_form", clear_on_submit=True):
        key = st.text_input("Customer ID (Key)")
        value_json = st.text_area("Cart Data (JSON Value)", placeholder='{"items": ["laptop"], "total": 1200}')
        submit = st.form_submit_button("Store Data")
        
        if submit:
            try:
                parsed_val = json.loads(value_json)
                # Step B: Record creation timestamp for TTL
                st.session_state.kv_store[key] = {
                    "data": parsed_val,
                    "timestamp": time.time(),
                    "size": sys.getsizeof(str(parsed_val)) # Step C: Calculate bytes
                }
                st.success(f"Key '{key}' stored successfully!")
            except json.JSONDecodeError:
                st.error("Invalid JSON format!")

with col2:
    st.header("GET: Search Session")
    search_key = st.text_input("Enter Customer ID to retrieve:")
    if search_key:
        if search_key in st.session_state.kv_store:
            result = st.session_state.kv_store[search_key]
            st.json(result["data"])
            st.info(f"Size: {result['size']} bytes | Created: {time.ctime(result['timestamp'])}")
        else:
            st.error("Key not found!")

# Step B: TTL Cleanup Logic
st.divider()
st.header("🧹 Lifecycle Management (TTL)")

if st.button("Run TTL Cleanup (Delete records > 60s)"):
    current_time = time.time()
    keys_to_delete = [k for k, v in st.session_state.kv_store.items() if current_time - v['timestamp'] > 60]
    for k in keys_to_delete:
        del st.session_state.kv_store[k]
    st.warning(f"Cleaned up {len(keys_to_delete)} expired keys.")

# Display Status Table
if st.session_state.kv_store:
    status_data = []
    for k, v in st.session_state.kv_store.items():
        is_expired = "Expired" if time.time() - v['timestamp'] > 60 else "Active"
        status_data.append({"Key": k, "Status": is_expired, "Created": time.ctime(v['timestamp'])})
    st.table(pd.DataFrame(status_data))

# Step C: Memory Analytics & Charts
st.divider()
st.header("📊 Infrastructure Analytics")

if st.session_state.kv_store:
    # Memory consumption bar chart
    memory_data = {k: v['size'] for k, v in st.session_state.kv_store.items()}
    df_memory = pd.DataFrame(list(memory_data.items()), columns=['Customer ID', 'Bytes'])
    
    m1, m2 = st.columns([1, 2])
    
    total_cache_weight = sum(memory_data.values())
    m1.metric("Total Cache Weight", f"{total_cache_weight} Bytes")
    
    m2.bar_chart(df_memory.set_index('Customer ID'))
else:
    st.info("No data in cache to analyze.")
