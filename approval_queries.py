import streamlit as st
from concurrent.futures import ThreadPoolExecutor
from supabase_client import get_supabase

@st.cache_data(ttl=15, show_spinner=False)
def count_records(table, department, mode):
    query = get_supabase().table(table).select("id", count="exact", head=True).eq("department", department)
    if mode == "hod_pending": query = query.eq("hod_approval", "UN KNOWN").eq("admin_approval", "UN KNOWN")
    elif mode == "hod_denied": query = query.eq("hod_approval", "DENIED")
    elif mode == "hod_approved_pending": query = query.eq("hod_approval", "APPROVED").eq("admin_approval", "UN KNOWN")
    elif mode == "admin_hod_denied": query = query.eq("hod_approval", "DENIED").eq("admin_approval", "UN KNOWN")
    elif mode == "admin_hod_approved": query = query.eq("hod_approval", "APPROVED").in_("admin_approval", ["UN KNOWN", "DENIED"])
    elif mode == "admin_approved": query = query.eq("admin_approval", "APPROVED")
    elif mode == "admin_denied": query = query.eq("admin_approval", "DENIED")
    else: return 0
    return int(query.execute().count or 0)

@st.cache_data(ttl=15, show_spinner=False)
def count_records_batch(items):
    items = tuple(items)
    if not items:
        return []
    with ThreadPoolExecutor(max_workers=min(6, len(items))) as pool:
        return list(pool.map(lambda item: count_records(*item), items))


@st.cache_data(ttl=10, show_spinner=False)
def fetch_records(table, department, mode, limit=500):
    query = get_supabase().table(table).select("id,faculty_id,faculty_name,hod_approval,admin_approval").eq("department", department)
    if mode == "hod_pending": query = query.eq("hod_approval", "UN KNOWN").eq("admin_approval", "UN KNOWN")
    elif mode == "hod_denied": query = query.eq("hod_approval", "DENIED")
    elif mode == "hod_approved_pending": query = query.eq("hod_approval", "APPROVED").eq("admin_approval", "UN KNOWN")
    elif mode == "admin_hod_denied": query = query.eq("hod_approval", "DENIED").eq("admin_approval", "UN KNOWN")
    elif mode == "admin_hod_approved": query = query.eq("hod_approval", "APPROVED").in_("admin_approval", ["UN KNOWN", "DENIED"])
    elif mode == "admin_approved": query = query.eq("admin_approval", "APPROVED")
    elif mode == "admin_denied": query = query.eq("admin_approval", "DENIED")
    else: return []
    return query.order("id", desc=True).limit(limit).execute().data or []

@st.cache_data(ttl=15, show_spinner=False)
def fetch_record(table, department, record_id):
    response = get_supabase().table(table).select("*").eq("department", department).eq("id", record_id).limit(1).execute()
    return response.data[0] if response.data else None

def update_hod_record(table, department, record_id, new_status, current_status, require_admin_unknown=False):
    query = get_supabase().table(table).update({"hod_approval": new_status}).eq("department", department).eq("id", record_id)
    if current_status == "UN KNOWN": query = query.eq("hod_approval", "UN KNOWN").eq("admin_approval", "UN KNOWN")
    else: query = query.eq("hod_approval", current_status)
    if require_admin_unknown: query = query.eq("admin_approval", "UN KNOWN")
    return bool(query.select("id").execute().data)

def update_admin_record(table, department, record_id, new_status):
    query = get_supabase().table(table).update({"admin_approval": new_status}).eq("department", department).eq("id", record_id)
    return bool(query.select("id").execute().data)

def clear_approval_cache():
    count_records.clear()
    count_records_batch.clear()
    fetch_records.clear()
    fetch_record.clear()
