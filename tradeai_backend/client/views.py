import threading

import pyotp
import traceback

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
# from rest_framework.response import JsonResponse
from rest_framework.views import APIView
from django.http import JsonResponse
from Brokers import MultiBrokerHandler
from Brokers.CliDeps.OptxChain import OptxChain
from DillSerializer import CustomCache
from TTTFEPS.settings import ttuser_session_key
import json
import psutil
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR
# from overnightsl.models import ClientLoginTracker
from django.utils import timezone
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from django.db import transaction
from .models import WatchlistDetails, WatchlistMaster, clientsDetails, ProxyIP
from .serializers import ClientDetailsSerializer, WatchlistDetailsSerializer, WatchlistMasterSerializer
from rest_framework.decorators import api_view
from Brokers.Handler import MultiBrokerHandler
from rest_framework.parsers import MultiPartParser
import pandas as pd
import tempfile
import os
from django.forms.models import model_to_dict


import requests 

# AUTHMEPY_IP_API = "http://localhost:8001/ipbouncing/api/get-or-assign-ip/"

AUTHMEPY_IP_API = "http://tradeai1-dev.wealthwisers.in/ipbouncing/api/get-or-assign-ip/"

from cryptography.fernet import Fernet
from django.conf import settings

fernet = Fernet(settings.SECRET_ENCRYPTION_KEY)

def encrypt_data(text: str) -> str:
    return fernet.encrypt(text.encode()).decode()

def decrypt_data(token: str) -> str:
    return fernet.decrypt(token.encode()).decode()


class ClientLoginView(APIView):
    parser_classes = [MultiPartParser]

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            def get_int(val, default=0):
                try:
                    return int(float(val)) if val and val not in ["undefined", "null", "NaN"] else default
                except (ValueError, TypeError):
                    return default

            allowed_clients = get_int(request.data.get("allowed_clients", 0))
            availed_clients = get_int(request.data.get("availed_clients", 0))
            sb_id = request.data.get("dealer_id", None)

            if CustomCache.get(ttuser_session_key):
                CustomCache.delete(ttuser_session_key)
    

            if 'file' not in request.FILES:
                return Response({"message": "No file uploaded", "status": "error"}, status=status.HTTP_400_BAD_REQUEST)

            uploaded_file = request.FILES['file']
            file_name = uploaded_file.name.lower()

            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file_name)[-1]) as tmp:
                for chunk in uploaded_file.chunks():
                    tmp.write(chunk)
                tmp_path = tmp.name

            # Load DataFrame from file
            if file_name.endswith(".csv"):
                df = pd.read_csv(tmp_path)
            elif file_name.endswith((".xls", ".xlsx")):
                df = pd.read_excel(tmp_path)
            else:
                return Response({"message": "Unsupported file type", "status": "error"}, status=status.HTTP_400_BAD_REQUEST)

            os.unlink(tmp_path)
            df = df.where(pd.notnull(df), None)
            df.columns = [col.strip() for col in df.columns]
            lower_col_map = {col.lower(): col for col in df.columns}

            # Required Columns
            required_columns = ['Client ID', 'ClientName', 'Broker', 'apiKey', 'secretKey',
                                'password', 'dob', 'totp', 'appName', 'appSource', 'pin', 'email',
                                'encKey', 'userId', 'isActiveWebSocket', 'marketSecretKey', 'marketApiKey']

            # Validate Columns
            missing_columns = [col for col in required_columns if col.lower() not in lower_col_map]
            extra_columns = [col for col in df.columns if col not in [lower_col_map[col.lower()] for col in required_columns if col.lower() in lower_col_map]]

            if missing_columns:
                return Response({
                    "message": "Please upload a valid Excel or CSV sheet.",
                    "status": "Invalid file",
                    "missing_columns": missing_columns,
                    "extra_columns": extra_columns
                }, status=status.HTTP_200_OK)

            def clean_val(v):
                if pd.isna(v): return None
                if isinstance(v, str):
                    v = v.strip()
                    return None if v.lower() in ["", "na", "nan", "none", "<na>"] else v
                return v

            column_lookup = {col: lower_col_map[col.lower()] for col in required_columns}
            valid_clients = df[df[column_lookup['Client ID']].notna() & df[column_lookup['Broker']].notna()]
            uploaded_client_count = len(valid_clients)
            total_clients = uploaded_client_count + availed_clients

            if allowed_clients < total_clients:
                return Response({
                    "message": f"Client limit exceeded. You can add up to {allowed_clients} clients, but you're trying to add {uploaded_client_count}.",
                    "allowed_clients": allowed_clients,
                    "availed_clients": availed_clients,
                    "uploading_now": uploaded_client_count,
                    "total_after_upload": total_clients,
                    "status": "error"
                }, status=status.HTTP_400_BAD_REQUEST)

            uploaded_client_ids = []
            clients_with_assigned_ip = []
            # Save clients to DB (update or create)
            # Prepare client data and fetch IPs in parallel
            client_rows = []
            for _, row in valid_clients.iterrows():
                broker = clean_val(row[column_lookup['Broker']])
                client_id = clean_val(row[column_lookup['Client ID']])
                if not broker or not client_id:
                    continue
                
                excel_proxy_ip = clean_val(row[lower_col_map['proxy_ip']]) if 'proxy_ip' in lower_col_map else None
                client_rows.append({
                    'client_id': client_id,
                    'broker': broker,
                    'row': row,
                    'excel_proxy_ip': excel_proxy_ip
                })

            def fetch_ip_for_client(c_data):
                cid = c_data['client_id']
                if c_data['excel_proxy_ip']:
                    return cid, c_data['excel_proxy_ip'], {
                        'port': clean_val(c_data['row'][lower_col_map['port']]) if 'port' in lower_col_map else 8080,
                        'username': clean_val(c_data['row'][lower_col_map['proxy_username']]) if 'proxy_username' in lower_col_map else '',
                        'password': clean_val(c_data['row'][lower_col_map['proxy_password']]) if 'proxy_password' in lower_col_map else ''
                    }
                try:
                    resp = requests.post(AUTHMEPY_IP_API, json={"client_id": cid, "sb_id": sb_id}, timeout=5)
                    if resp.status_code == 200:
                        ip_info = resp.json()
                        return cid, ip_info.get("proxy_ip"), ip_info
                except Exception as e:
                    print(f"Exception during IP API call for client_id {cid}: {str(e)}")
                return cid, None, {}

            from concurrent.futures import ThreadPoolExecutor, as_completed
            ip_results = {}
            with ThreadPoolExecutor(max_workers=20) as executor:
                futures = [executor.submit(fetch_ip_for_client, c) for c in client_rows]
                for future in as_completed(futures):
                    cid, ip, data = future.result()
                    ip_results[cid] = (ip, data)

            uploaded_client_ids = []
            clients_with_assigned_ip = []

            with transaction.atomic():
                for c_data in client_rows:
                    client_id = c_data['client_id']
                    broker = c_data['broker']
                    row = c_data['row']
                    assigned_ip, ip_data = ip_results.get(client_id, (None, {}))
                    
                    uploaded_client_ids.append(client_id)

                    dob_val = row.get(column_lookup['dob'])
                    dob_str = None
                    if pd.notna(dob_val):
                        dob_clean = str(int(dob_val)) if isinstance(dob_val, (int, float)) else str(dob_val)
                        dob_clean = dob_clean.replace("-", "").replace("/", "").strip()
                        dob_str = dob_clean.zfill(8)

                    defaults = {
                        'client_name': clean_val(row[column_lookup["ClientName"]]),
                        'broker': broker,
                        'apiKey': clean_val(row[column_lookup["apiKey"]]),
                        'secretKey': clean_val(row[column_lookup["secretKey"]]),
                        'password': clean_val(row[column_lookup["password"]]),
                        'dob': dob_str,
                        'totp': clean_val(row[column_lookup["totp"]]),
                        'appName': clean_val(row[column_lookup["appName"]]),
                        'appSource': clean_val(row[column_lookup["appSource"]]),
                        'pin': clean_val(row[column_lookup["pin"]]),
                        'email': clean_val(row[column_lookup["email"]]),
                        'encKey': clean_val(row[column_lookup["encKey"]]),
                        'userId': clean_val(row[column_lookup["userId"]]),
                        'isActiveWebSocket': clean_val(row[column_lookup["isActiveWebSocket"]]) or False,
                        'marketSecretKey': clean_val(row[column_lookup["marketSecretKey"]]),
                        'marketApiKey': clean_val(row[column_lookup["marketApiKey"]]),
                        'consumerKey': clean_val(row[lower_col_map['consumerkey']]) if 'consumerkey' in lower_col_map else None,
                        'mobileNumber': clean_val(row[lower_col_map['mobilenumber']]) if 'mobilenumber' in lower_col_map else None,
                        'UCC': clean_val(row[lower_col_map['ucc']]) if 'ucc' in lower_col_map else None,
                        'MPIN': clean_val(row[lower_col_map['mpin']]) if 'mpin' in lower_col_map else None,
                    }

                    clientsDetails.objects.update_or_create(client_id=client_id, defaults=defaults)
                    
                    if assigned_ip:
                        clients_with_assigned_ip.append(client_id)
                        try:
                            encrypted_proxy_ip = encrypt_data(assigned_ip)
                            encrypted_broker = encrypt_data(broker)

                            ProxyIP.objects.update_or_create(
                                client_id=client_id,
                                defaults={
                                    'port': ip_data.get('port', 8080),
                                    'username': ip_data.get('username', ''),
                                    'password': ip_data.get('password', ''),
                                    'proxy_ip': assigned_ip,
                                    'broker': broker, 
                                    'encrypted_data': f"ProxyIP: {encrypted_proxy_ip}, Broker: {encrypted_broker}"
                                }
                            )
                        except Exception as e:
                            print(f"ProxyIP save error for {client_id}: {e}")

                if assigned_ip:
                    clients_with_assigned_ip.append(client_id)
                    try:
                        encrypted_proxy_ip = encrypt_data(assigned_ip)
                        encrypted_broker = encrypt_data(broker)

                        ProxyIP.objects.update_or_create(
                            client_id=client_id,
                            defaults={
                                'port': ip_data.get('port', 8080),
                                'username': ip_data.get('username', ''),
                                'password': ip_data.get('password', ''),
                                'proxy_ip': assigned_ip,
                                'broker': broker, 
                                'encrypted_data': f"ProxyIP: {encrypted_proxy_ip}, Broker: {encrypted_broker}"
                            }
                        )
                       
                    except Exception as e:
                        print(f"ProxyIP save error for {client_id}: {e}")
                    
            ProxyIP.objects.filter(client_id__in=uploaded_client_ids).exclude(client_id__in=clients_with_assigned_ip).delete()


            all_clients = clientsDetails.objects.all().order_by("id")
            login_data = {}

            # Fetch all ProxyIPs at once to avoid N+1 queries
            proxy_ips = {p.client_id: p.proxy_ip for p in ProxyIP.objects.all()}
            
            for client in all_clients:
                proxy_ip = proxy_ips.get(client.client_id)
                login_data.setdefault(client.broker, []).append({
                    "client_code": client.client_id,
                    "client_name": client.client_name,
                    "broker": client.broker,
                    "apiKey": client.apiKey,
                    "secretKey": client.secretKey,
                    "password": client.password,
                    "dob": client.dob,
                    "totp": client.totp,
                    "appName": client.appName,
                    "appSource": client.appSource,
                    "pin": client.pin,
                    "email": client.email,
                    "encKey": client.encKey,
                    "userId": client.userId,
                    "isActiveWebSocket": client.isActiveWebSocket,
                    "marketSecretKey": client.marketSecretKey,
                    "marketApiKey": client.marketApiKey,
                    "consumerKey": client.consumerKey,
                    "mobileNumber": client.mobileNumber,
                    "UCC": client.UCC,
                    "MPIN": client.MPIN,
                    "proxy_ip": proxy_ip,
                })
            
            # Optimized MultiBroker login: call once for all clients
            obj = MultiBrokerHandler(login_data)
            login_response = obj.login()
            

            with transaction.atomic():
                for broker, client_responses in login_response.items():
                    for client_info in client_responses:
                        client_id, status_val = None, None
                        for key, val in client_info.items():
                            if key != "description":
                                client_id = key
                                status_val = val
                                break
                        description = str(client_info.get("description", "")).replace("\\", "").strip()
                        login_status = "LoggedIn" if (status_val and str(status_val).lower() == "success") or ("success" in description.lower()) else "LoggedOut"

                        if client_id:
                            clientsDetails.objects.filter(client_id=client_id).update(
                                login_status=login_status,
                                login_message=description or "No message returned"
                            )

            # CustomCache.set("ttuser_session_key", {"obj": obj, "response": login_response})
            CustomCache.set(ttuser_session_key, obj)

            # Final API Response
            columns = required_columns
            rows = []
            api_body = {}

            # Fetch all ProxyIPs at once to avoid N+1 queries
            proxy_ips = {p.client_id: p.proxy_ip for p in ProxyIP.objects.all()}
            
            for client in clientsDetails.objects.all().order_by("id"):
                proxy_ip = proxy_ips.get(client.client_id)
                row = {
                    "id": client.id,
                    "Client ID": client.client_id,
                    "ClientName": client.client_name,
                    "Broker": client.broker,
                    "apiKey": client.apiKey,
                    "secretKey": client.secretKey,
                    "password": client.password,
                    "dob": client.dob,
                    "totp": client.totp,
                    "appName": client.appName,
                    "appSource": client.appSource,
                    "pin": client.pin,
                    "email": client.email,
                    "encKey": client.encKey,
                    "userId": client.userId,
                    "isActiveWebSocket": client.isActiveWebSocket,
                    "marketSecretKey": client.marketSecretKey,
                    "marketApiKey": client.marketApiKey,
                    "rowStatus": {"status": True, "data": {}},
                    "loginStatus": client.login_status or "LoggedOut",
                    "ltpStatus": False,
                    "description": client.login_message or "",
                    "proxy_ip": proxy_ip,
                   
                }
                rows.append(row)
                api_body.setdefault(client.broker, []).append(row)

            return Response({
                "columns": columns,
                "rows": rows,
                "apiBody": api_body
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "message": "Something went wrong",
                "error": str(e),
                "trace": traceback.format_exc()
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SingleClientLoginView(APIView):
    def post(self, request):
        sb_id = request.data.get("dealer_id", None)
        try:
            data = request.data

            # Helper to clean values
            def clean(v):
                if v in [None, '', 'NaN', 'nan', '<na>', 'none']:
                    return None
                return str(v).strip()

            client_id = clean(data.get("client_id"))
            broker = clean(data.get("broker"))

            assigned_ip = None
            ip_data = {}
            try:
                resp = requests.post(AUTHMEPY_IP_API, json={"client_id": client_id, "sb_id": sb_id}, timeout=5)
                if resp.status_code == 200:
                    ip_data = resp.json()
                    assigned_ip = ip_data.get("proxy_ip")
            except Exception as e:
                print(f"[IP API ERROR] {client_id}: {str(e)}")

            # Convert dob
            dob_val = data.get("dob")
            if dob_val and isinstance(dob_val, (int, float)):
                dob_val = str(int(dob_val))
            elif dob_val:
                dob_val = str(dob_val).replace("-", "").replace("/", "").strip()

            defaults = {
                'client_name': clean(data.get("client_name")),
                'broker': broker,
                'apiKey': clean(data.get("apiKey")),
                'secretKey': clean(data.get("secretKey")),
                'password': clean(data.get("password")),
                'dob': dob_val,
                'totp': clean(data.get("totp")),
                'appName': clean(data.get("appName")),
                'appSource': clean(data.get("appSource")),
                'pin': clean(data.get("pin")),
                'email': clean(data.get("email")),
                'encKey': clean(data.get("encKey")),
                'userId': clean(data.get("userId")),
                'isActiveWebSocket': data.get("isActiveWebSocket") in [True, 'true', 'True', '1'],
                'marketSecretKey': clean(data.get("marketSecretKey")),
                'marketApiKey': clean(data.get("marketApiKey")),
            }

            if client_id:  # Proceed only if client_id exists
                clientsDetails.objects.update_or_create(client_id=client_id, defaults=defaults)

            if assigned_ip:
                try:
                    encrypted_proxy_ip = encrypt_data(assigned_ip)
                    encrypted_broker = encrypt_data(broker)

                    ProxyIP.objects.update_or_create(
                        client_id=client_id,
                        defaults={
                            'port': ip_data.get('port', 8080),
                            'username': ip_data.get('username', ''),
                            'password': ip_data.get('password', ''),
                            'proxy_ip': assigned_ip,
                            'broker': broker,
                            'encrypted_data': f"ProxyIP: {encrypted_proxy_ip}, Broker: {encrypted_broker}"
                        }
                    )
                except Exception as e:
                    print(f"[Proxy Save Error] {client_id}: {str(e)}")


                # Perform login
                login_data = {
                    broker: [{
                        "client_code": client_id,
                        **defaults
                    }]
                }

                obj = MultiBrokerHandler(login_data)
                login_response = obj.login()
                print("Login Response:", login_response)

                # Parse login response
                status_val, description = None, ""
                for broker_name, client_list in login_response.items():
                    for client_info in client_list:
                        for key, val in client_info.items():
                            if key != "description":
                                status_val = val
                            if key == "description":
                                description = val

                login_status = "LoggedIn" if status_val and str(status_val).lower() == "success" or "success" in description.lower() else "LoggedOut"

                clientsDetails.objects.filter(client_id=client_id).update(
                    login_status=login_status,
                    login_message=description or "No message returned"
                )

            # Prepare response
            required_columns = ['Client ID', 'ClientName', 'Broker', 'apiKey', 'secretKey',
                                'password', 'dob', 'totp', 'appName', 'appSource', 'pin', 'email',
                                'encKey', 'userId', 'isActiveWebSocket', 'marketSecretKey', 'marketApiKey']

            columns = required_columns
            rows, api_body = [], {}

            # Fetch all ProxyIPs at once to avoid N+1 queries
            proxy_ips = {p.client_id: p.proxy_ip for p in ProxyIP.objects.all()}
            
            all_clients = clientsDetails.objects.all().order_by("id")
            for client in all_clients:
                proxy_ip = proxy_ips.get(client.client_id)
                row = {
                    "id": client.id,
                    "Client ID": client.client_id,
                    "ClientName": client.client_name,
                    "Broker": client.broker,
                    "apiKey": client.apiKey,
                    "secretKey": client.secretKey,
                    "password": client.password,
                    "dob": client.dob,
                    "totp": client.totp,
                    "appName": client.appName,
                    "appSource": client.appSource,
                    "pin": client.pin,
                    "email": client.email,
                    "encKey": client.encKey,
                    "userId": client.userId,
                    "isActiveWebSocket": client.isActiveWebSocket,
                    "marketSecretKey": client.marketSecretKey,
                    "marketApiKey": client.marketApiKey,
                    "rowStatus": {
                        "status": True,
                        "data": {}
                    },
                    "loginStatus": client.login_status or "LoggedOut",
                    "ltpStatus": False,
                    "description": client.login_message or "",
                    "proxy_ip": proxy_ip,
                }
                rows.append(row)
                api_body.setdefault(client.broker, []).append(row)

            return Response({
                "columns": columns,
                "rows": rows,
                "apiBody": api_body
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "message": "Something went wrong",
                "error": str(e),
                "trace": traceback.format_exc()
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class GetAllClientsView(APIView):
    def get(self, request):
        try:
            all_clients = clientsDetails.objects.all().order_by("id")

            if not all_clients.exists():
                return Response({
                    "message": "No clients found",
                    "columns": [],
                    "rows": [],
                    "apiBody": {},
                    "status": "failed",
                    "method": "GET"
                }, status=status.HTTP_404_NOT_FOUND)

            FIELD_NAME_MAPPING = {
                "client_id": "Client ID",
                "client_name": "ClientName",
                "broker": "Broker",
                "apiKey": "apiKey",
                "secretKey": "secretKey",
                "password": "password",
                "dob": "dob",
                "totp": "totp",
                "appName": "appName",
                "appSource": "appSource",
                "pin": "pin",
                "email": "email",
                "encKey": "encKey",
                "userId": "userId",
                "isActiveWebSocket": "isActiveWebSocket",
                "marketSecretKey": "marketSecretKey",
                "marketApiKey": "marketApiKey",
            }

            columns = list(FIELD_NAME_MAPPING.values())
            rows, api_body = [], {}

            # Fetch all ProxyIPs at once to avoid N+1 queries
            proxy_ips = {p.client_id: p.proxy_ip for p in ProxyIP.objects.all()}

            for client in all_clients:
                row_data = {
                    "id": client.id
                }

                for model_field, display_field in FIELD_NAME_MAPPING.items():
                    row_data[display_field] = getattr(client, model_field)

                proxy_ip = proxy_ips.get(client.client_id)

                row_data["rowStatus"] = {"status": True, "data": {}}
                row_data["loginStatus"] = client.login_status or "LoggedOut"
                row_data["ltpStatus"] = False
                row_data["description"] = client.login_message or ""
                row_data["proxyIP"] = proxy_ip

                rows.append(row_data)
                api_body.setdefault(client.broker.strip().upper(), []).append(row_data)

            return Response({
                "columns": columns,
                "rows": rows,
                "apiBody": api_body,
                "message": "Client data retrieved successfully",
                "status": "success",
                "method": "GET"
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "message": f"An error occurred: {str(e)}",
                "columns": [],
                "rows": [],
                "apiBody": {},
                "status": "failed",
                "method": "GET"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ReconnectClientsView(APIView):
    def get(self, request):
        import time
        import statistics
        from concurrent.futures import ThreadPoolExecutor, as_completed

        try:
            all_clients = clientsDetails.objects.all().order_by("id")
            if not all_clients.exists():
                return Response(
                    {
                        "columns": [],
                        "rows": [],
                        "apiBody": {},
                        "message": "Session expired and no client data found",
                        "status": "error",
                        "method": "GET"
                    },
                    status=status.HTTP_200_OK
                )

            # ============================================================
            #  HIGH-ACCURACY LATENCY CHECK (Multi-Sample, Median-Based)
            # ============================================================
            LATENCY_SAMPLES = 1           # Reduced from 3 to 1 for speed
            LATENCY_TIMEOUT = 5           # Reduced from 12 to 5 seconds
            TEST_URL = "http://httpbin.org/ip"

            def _single_ping(proxies, timeout):
                """Perform a single HTTP request through the proxy and return latency in ms."""
                start = time.perf_counter()
                resp = requests.get(TEST_URL, proxies=proxies, timeout=timeout)
                resp.raise_for_status()
                end = time.perf_counter()
                return int((end - start) * 1000)

            def check_proxy_latency(client_id, proxy_ip, port, username, password):
                """
                Test proxy latency with multiple samples for high accuracy.
                Returns: (client_id, status_label, latency_ms)
                
                Status Thresholds (per SEBI guidelines):
                    500ms  - 2000ms  → GOOD
                    2000ms - 4000ms  → NORMAL
                    4000ms+          → BAD
                    Connection fail  → DEAD
                    No proxy config  → NOTCONFIGURED
                """
                if not proxy_ip:
                    return client_id, "NOTCONFIGURED", 0

                proxies = {
                    "http":  f"http://{username}:{password}@{proxy_ip}:{port}",
                    "https": f"http://{username}:{password}@{proxy_ip}:{port}"
                }

                latencies = []
                for attempt in range(LATENCY_SAMPLES):
                    try:
                        ms = _single_ping(proxies, LATENCY_TIMEOUT)
                        latencies.append(ms)
                    except Exception:
                        # This sample failed; continue to next sample
                        pass

                # If ALL samples failed → proxy is DEAD
                if len(latencies) == 0:
                    return client_id, "DEAD", 0

                # Use median for accuracy (resistant to outliers)
                latency_ms = int(statistics.median(latencies))

                # Classify based on user-specified thresholds
                if latency_ms < 500:
                    status_label = "GOOD"       # Below 500ms is excellent
                elif 500 <= latency_ms <= 2000:
                    status_label = "GOOD"
                elif 2001 <= latency_ms <= 4000:
                    status_label = "NORMAL"
                else:
                    status_label = "BAD"

                return client_id, status_label, latency_ms

            # --- Gather proxy data for all clients ---
            latency_results = {}
            proxy_data_list = []

            # Fetch all ProxyIPs at once to avoid N+1 queries
            proxy_map = {p.client_id: p for p in ProxyIP.objects.all()}
            
            for client in all_clients:
                proxy = proxy_map.get(client.client_id)
                if proxy:
                    proxy_data_list.append(
                        (client.client_id, proxy.proxy_ip, proxy.port, proxy.username, proxy.password)
                    )
                else:
                    # No proxy configured for this client
                    latency_results[client.client_id] = {
                        "ip_status": "NOTCONFIGURED",
                        "ip_latency": 0
                    }

            # --- Run latency checks in parallel (max 50 threads) ---
            with ThreadPoolExecutor(max_workers=50) as executor:
                futures = [
                    executor.submit(check_proxy_latency, *proxy_args)
                    for proxy_args in proxy_data_list
                ]
                for future in as_completed(futures):
                    cid, l_status, l_ms = future.result()
                    latency_results[cid] = {
                        "ip_status": l_status,
                        "ip_latency": l_ms
                    }

            # ============================================================
            #  RECONNECT LOGIN LOGIC
            # ============================================================
            login_data = {}
            # Use the already fetched proxy_map (or proxy_ips)
            for client in all_clients:
                proxy_ip = proxy_map.get(client.client_id).proxy_ip if proxy_map.get(client.client_id) else None

                login_data.setdefault(client.broker.strip().upper(), []).append({
                    "client_code": client.client_id,
                    "client_name": client.client_name,
                    "broker": client.broker,
                    "apiKey": client.apiKey,
                    "secretKey": client.secretKey,
                    "password": client.password,
                    "dob": client.dob,
                    "totp": client.totp,
                    "appName": client.appName,
                    "appSource": client.appSource,
                    "pin": client.pin,
                    "email": client.email,
                    "encKey": client.encKey,
                    "userId": client.userId,
                    "isActiveWebSocket": client.isActiveWebSocket,
                    "marketSecretKey": client.marketSecretKey,
                    "marketApiKey": client.marketApiKey,
                    "proxy_ip": proxy_ip,
                })

            obj = MultiBrokerHandler(login_data)
            login_response = obj.login()

            with transaction.atomic():
                for broker, client_responses in login_response.items():
                    for client_info in client_responses:
                        client_id, status_val = None, None
                        for key, val in client_info.items():
                            if key != "description":
                                client_id = key
                                status_val = val
                                break
                        description = str(client_info.get("description", "")).replace("\\", "").strip()
                        login_status = "LoggedIn" if (status_val and str(status_val).lower() == "success") or ("success" in description.lower()) else "LoggedOut"

                        if client_id:
                            client_obj = all_clients.filter(client_id=client_id).first()
                            if client_obj:
                                is_active_ws = client_info.get("isActiveWebSocket")
                                if is_active_ws is None:
                                    is_active_ws = client_obj.isActiveWebSocket
                                
                                # Use filter().update() for efficiency even inside transaction
                                clientsDetails.objects.filter(client_id=client_id).update(
                                    login_status=login_status,
                                    login_message=description or "No message returned",
                                    isActiveWebSocket=is_active_ws
                                )

            # ============================================================
            #  BUILD RESPONSE
            # ============================================================
            columns = [
                'Client ID', 'ClientName', 'Broker', 'apiKey', 'secretKey',
                'password', 'dob', 'totp', 'appName', 'appSource', 'pin', 'email',
                'encKey', 'userId', 'isActiveWebSocket', 'marketSecretKey', 'marketApiKey',
                'IP Status', 'IP Latency'
            ]

            rows = []
            api_body = {}

            # Re-fetch all clients in one go to get updated statuses for response
            updated_clients = clientsDetails.objects.all().order_by("id")
            for client in updated_clients:
                proxy_ip = proxy_map.get(client.client_id).proxy_ip if proxy_map.get(client.client_id) else None
                l_res = latency_results.get(
                    client.client_id,
                    {"ip_status": "NOTCONFIGURED", "ip_latency": 0}
                )

                row = {
                    "id": client.id,
                    "Client ID": client.client_id,
                    "ClientName": client.client_name,
                    "Broker": client.broker,
                    "apiKey": client.apiKey,
                    "secretKey": client.secretKey,
                    "password": client.password,
                    "dob": client.dob,
                    "totp": client.totp,
                    "appName": client.appName,
                    "appSource": client.appSource,
                    "pin": client.pin,
                    "email": client.email,
                    "encKey": client.encKey,
                    "userId": client.userId,
                    "isActiveWebSocket": client.isActiveWebSocket,
                    "marketSecretKey": client.marketSecretKey,
                    "marketApiKey": client.marketApiKey,
                    "rowStatus": {"status": True, "data": {}},
                    "loginStatus": client.login_status or "LoggedOut",
                    "ltpStatus": False,
                    "description": client.login_message or "",
                    "proxy_ip": proxy_ip,
                    "ip_status": l_res["ip_status"],
                    "ip_latency": f"{l_res['ip_latency']} ms",
                }
                rows.append(row)
                api_body.setdefault(client.broker, []).append(row)
            CustomCache.set(ttuser_session_key, obj)

            return Response({
                "columns": columns,
                "rows": rows,
                "apiBody": api_body,
                "message": "Client reconnected and IP latency checked successfully",
                "status": "success",
                "method": "GET"
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "message": "Something went wrong during reconnect",
                "error": str(e),
                "trace": traceback.format_exc()
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteClientView(APIView):
    def delete(self, request, *args, **kwargs):
        client_id = kwargs.get("client_id", None)
        if client_id:
            try:
                client = clientsDetails.objects.get(client_id=client_id)
                client.delete()
                return JsonResponse({
                    'message': f'Client with ID {client_id} deleted successfully.',
                    'status': 'success'
                }, status=200)
            except clientsDetails.DoesNotExist:
                return JsonResponse({
                    'message': f'Client with ID {client_id} not found.',
                    'status': 'error'
                }, status=404)
        else:
            clientsDetails.objects.all().delete()
            return JsonResponse({
                'message': 'All clients deleted successfully.',
                'status': 'success'
            }, status=200)


class UpdateClientView(APIView):
    def put(self, request, *args, **kwargs):
        client_id = kwargs.get("client_id", None)

        if not client_id:
            return JsonResponse({
                'message': 'Client ID is required.',
                'status': 'error'
            }, status=400)

        try:
            client = clientsDetails.objects.get(client_id=client_id)
        except clientsDetails.DoesNotExist:
            return JsonResponse({
                'message': f'Client with ID {client_id} not found.',
                'status': 'error'
            }, status=404)

        data = request.data
        normalized_data = {}
        for key, value in data.items():
            normalized_key = key.replace("_", "").lower()
            normalized_data[normalized_key] = value
        field_map = {
            "clientid": "client_id",
            "clientname": "client_name",
            "broker": "broker",
            "apikey": "apiKey",
            "secretkey": "secretKey",
            "password": "password",
            "dob": "dob",
            "totp": "totp",
            "appname": "appName",
            "appsource": "appSource",
            "pin": "pin",
            "email": "email",
            "enckey": "encKey",
            "userid": "userId",
            "loginstatus": "login_status",
            "loginmessage": "login_message",
            "isactivewebsocket": "isActiveWebSocket",
            "marketapikey": "marketApiKey",
            "marketsecretkey": "marketSecretKey"
        }

        for norm_key, model_field in field_map.items():
            if norm_key in normalized_data:
                setattr(client, model_field, normalized_data[norm_key])

        client.save()

        return JsonResponse({
            "message": f"Client with ID {client_id} updated successfully.",
            "status": "success",
            "updated_data": {
                field.name: getattr(client, field.name)
                for field in client._meta.fields
            }
        }, status=200)

class LoginView(APIView):

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'GET'}
                return JsonResponse(returning_resp, status=400)
            obj_data_resp = [x for x, y in obj.all_accounts.items() if y]
            returning_resp = {'message': 'Logged in Status', 'data': [obj_data_resp], 'error': False,
                              'status': 'success', 'method': 'GET'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            returning_resp = {'message': traceback.format_exc(), 'data': None, 'error': True, 'status': 'error',
                              'method': 'GET'}
            return JsonResponse(returning_resp, status=500)

    # to login the client
    def post(self, request, *args, **kwargs):
        try:
            CustomCache.delete(ttuser_session_key) if CustomCache.get(ttuser_session_key) else None
            obj = MultiBrokerHandler(request.data)
            data = request.data
            thread = threading.Thread(target=self.manage_clients_details_in_DB, args=(data,))
            thread.start()
            obj_data_resp = obj.login()
            CustomCache.set(ttuser_session_key, obj)
            if obj_data_resp:
                returning_resp = {'message': "Logged in", 'data': [obj_data_resp], 'error': False, 'status': 'success',
                                  'method': 'POST'}
                # try: #for overnightstop loss
                #     for broker, clients in data.items():
                #         for client_data in clients:
                #             client_id = client_data.get('client_code')
                #             client, created = ClientLoginTracker.objects.get_or_create(client_id=client_id)
                #             today = timezone.now().date()
                #             if not client.last_execution_timestamp or client.last_execution_timestamp.date() < today:
                #                 threading.Thread(target=obj.overnight_stoploss_manager).start()
                #                 client.last_execution_timestamp = timezone.now()
                #                 client.save()
                # except Exception as ex:
                #     print("Something went wrong")
                # threading.Thread(target=obj.overnight_stoploss_manager).start()
                return JsonResponse(returning_resp, status=201)
            returning_resp = {'message': "NA", 'data': [obj_data_resp], 'error': False, 'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=201)
        except Exception:
            err = traceback.format_exc()
            print(err)
            returning_resp = {'message': err, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=500)
    
    def manage_clients_details_in_DB(self, data):
        try:
            with transaction.atomic():
                clientsDetails.objects.all().delete()
                for broker, clients in data.items():
                    for client_data in clients:
                        client_code = client_data.get("client_code")
                        client_name = client_data.get("ClientName", None)
                        apiKey = client_data.get("apiKey", None)
                        secretKey = client_data.get("secretKey", None)
                        password = client_data.get("password", None)
                        dob = client_data.get("dob", None)
                        totp = client_data.get("totp", None)
                        appName = client_data.get("app_name", None)
                        appSource = client_data.get("app_source", None)
                        pin = client_data.get("pin", None)
                        email = client_data.get("email", None)
                        encKey = client_data.get("enc_key", None)
                        userId = client_data.get("user_id", None)
                        client_obj, created = clientsDetails.objects.update_or_create(
                            client_id=client_code,
                            defaults={
                                'client_name': client_name,
                                'broker': broker,
                                'apiKey': apiKey,
                                'secretKey': secretKey,
                                'password': password,
                                'dob': dob,
                                'totp': totp,
                                'appName': appName,
                                'appSource': appSource,
                                'pin': pin,
                                'email': email,
                                'encKey': encKey,
                                'userId': userId
                            }
                        )
        except Exception as e:
            print(str(e)) 

    def patch(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            new_creds = request.data
            for broker, credentials in new_creds.items():
                for credential in credentials:
                    if 'Client ID' in credential:
                        credential['client_code'] = credential.pop('Client ID')

            if obj is None:
                obj = MultiBrokerHandler(new_creds)
                login_status = obj.login()
            else:
                login_status = obj.update_all_clients_dict(new_creds)
                CustomCache.set(ttuser_session_key, obj)
            returning_resp = {'message': "Updated accounts", 'data': login_status, 'error': False, 'status': 'success',
                            'method': 'PATCH'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            returning_resp = {'message': traceback.format_exc(), 'data': None, 'error': True, 'status': 'error',
                            'method': 'PATCH'}
            return JsonResponse(returning_resp, status=500)
        
    def delete(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'DELETE'}
                return JsonResponse(returning_resp, status=400)
            obj_data_resp = list(obj.all_accounts.keys())
            CustomCache.delete(ttuser_session_key)
            returning_resp = {'message': 'Logged out', 'data': [obj_data_resp], 'error': False, 'status': 'success',
                              'method': 'GET'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            returning_resp = {'message': traceback.format_exc(), 'data': None, 'error': True, 'status': 'error',
                              'method': 'GET'}
            return JsonResponse(returning_resp, status=500)

class deleteSingleClient(APIView):
    def delete(self, request, client_id):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None or obj.all_accounts is None:
                return JsonResponse({"message": "Session Expired", "status": "error"}, status=status.HTTP_404_NOT_FOUND)
            else:
                obj.delete_client(client_id)
                return JsonResponse({"message": "Client logout successfully", "status": "success"}, status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({"message": "Something went wrong", "status": "error"}, status=status.HTTP_404_NOT_FOUND)

class MarginView(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        client_ids = request.data.get('client_ids', [])
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            res = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                   'method': 'POST'}
            return JsonResponse(res)
        obj_data_resp = obj.margin(client_ids)
        return JsonResponse({'message': 'POST request received', 'data': obj_data_resp})

class getClientsList(APIView):
    def post(self, request, *args, **kwargs):
        client_ids = request.data.get('client_ids', [])
        if client_ids:
            clients = clientsDetails.objects.filter(client_id__in=client_ids)
        else:
            clients = clientsDetails.objects.all()
        serializer = ClientDetailsSerializer(clients, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class investedMarginView(APIView):
    def post(self, request, *args, **kwargs):
        client_ids = request.data.get('client_ids', [])
        ltp = request.data.get('ltp')
        Percentage = request.data.get('Percentage')
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            res = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                   'method': 'POST'}
            return JsonResponse(res)
        obj_data_resp = obj.invested_margin(client_ids, ltp, Percentage= Percentage)
        return JsonResponse({'message': 'POST request received', 'data': obj_data_resp})
    
class investedQuantityForStock(APIView):
    def post(self, request, *args, **kwargs):
        client_ids:list = request.data.get('client_ids', [])
        scripcode:int = request.data.get('scripcode')
        exchange:str = request.data.get('exchange')
        if not scripcode or not exchange:
            return JsonResponse({'message': 'scripcode or exchange is missing'})
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            res = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed','method': 'POST'}
            return JsonResponse(res)
        obj_data_resp = obj.get_stock_quantity(client_ids, scripcode, exchange)
        return JsonResponse({'message': 'POST request received', 'data': obj_data_resp})
    
class lotsizeOfStock(APIView):
    def post(self, request, *args, **kwargs):
        scripcode:int = request.data.get('scripcode')
        if not scripcode:
            return JsonResponse({'message': 'scripcode is missing'})
        
        query = f"""
            SELECT Name, LotSize FROM scripbook where Scripcode = {scripcode}
        """

        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchone()

        if result:
            name = result[0]
            lot_size = int(result[1])
            return JsonResponse({"name": name, "lot_size": lot_size}, status=status.HTTP_200_OK)
        else:
            return JsonResponse({'message': 'Scripcode not found'}, status=status.HTTP_404_NOT_FOUND)
    
class BrokerHealthStatus(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get(self, request, *args, **kwargs):
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            res = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                   'method': 'POST'}
            return JsonResponse(res, status=400)
        obj_data_resp = obj.health_status()
        res = {'message': 'Health Status', 'data': obj_data_resp, 'error': False, 'status': 'success',
               'method': 'POST'}
        return JsonResponse(res, status=200)


class TotpGenerate(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        totp_h = request.data.get('totp', None)
        totp_func = pyotp.TOTP(totp_h, interval=30)
        totp = totp_func.now()
        res = {'message': 'TOTP Generated', 'data': totp, 'error': False, 'status': 'success',
               'method': 'POST'}
        return JsonResponse(res, status=200)


@csrf_exempt
def stop_service(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))

            port_number = data.get('port_number')

            if not port_number:
                return JsonResponse({'error': 'Port number is missing in the request'}, status=400)

            process_found = False
            for conn in psutil.net_connections(kind='inet'):
                if conn.laddr.port == port_number:
                    process_found = True
                    break

            if process_found:
                psutil.Process(conn.pid).terminate()

                return JsonResponse(
                    {'message': f'Django development server on port {port_number} stopped successfully'}, status=200)
            else:
                return JsonResponse({'error': f'No process found on port {port_number}'}, status=404)
        except json.JSONDecodeError as e:
            return JsonResponse({'error': f'Json Not Valid'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Error stopping Django development server: {str(e)}'}, status=500)
    else:
        return JsonResponse({'error': 'Invalid request method'}, status=400)


class OptionChain(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        sym = request.data.get('symbol', None)
        ltp = request.data.get('ltp', None)
        if not sym or not ltp:
            res = {'message': 'symbol, ltp, strike_delta is missing', 'data': None, 'error': True, 'status': 'failed',
                   'method': 'POST'}
            return JsonResponse(res, status=400)
        optxch = OptxChain(sym, ltp).atm
        res = {'message': 'ATM Generated', 'data': optxch, 'error': False, 'status': 'success',
               'method': 'POST'}
        return JsonResponse(res, status=200)
      
class optChainScripBook(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    

    def get_scripbook_data(self, full_name):
        query = f"""
            SELECT * FROM scripbook 
            WHERE CpType <> 'XX' 
            AND ISIN = '{full_name}' 
            AND Expiry != 0
            ORDER BY StrikeRate;
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            
            keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
            response_list = []
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'

                if row_dict['ExchType'] == 'D':
                    row_dict['ExchType'] = 'DERIVATIVES'
                elif row_dict['ExchType'] == 'C':
                    row_dict['ExchType'] = 'CASH'
            
                if row_dict['Expiry'] != "NA":
                    try:
                        if row_dict['Expiry']  == 0 or int(row_dict['Expiry']) == 0:
                            row_dict['Expiry'] = 0
                        else:
                            expiry_date = datetime.strptime(str(row_dict['Expiry']), '%Y%m%d')
                            row_dict['Expiry'] = expiry_date.strftime('%d-%b-%Y')
                    except:
                        row_dict['Expiry'] = 0
                response_list.append(row_dict)

        return response_list
    
    def getExcTypeByScripCode(scrip_code:int):
        query = f"""
            SELECT ExchType FROM scripbook 
            WHERE Scripcode = '{scrip_code}';
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).scalar()
            
            if result:
                response = result.upper()
            else:
                response = "NA"
        return response

    def post(self, request, *args, **kwargs):
        try:
            full_name = request.data.get('full_name')

            if len(full_name) < 2:
                return JsonResponse({"error": "Full name should be at least 2 characters long"}, status=400)
            
            result = self.get_scripbook_data(full_name)
            return JsonResponse({"data": result}, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        

class optChainScripCode(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    

    def get_scripCode_data(self, full_name, exch, exch_type, cp_type):
        query = f"""
            SELECT * FROM scripbook 
            WHERE Exch = '{exch}' 
            AND ExchType = '{exch_type}' 
            AND ISIN = '{full_name}'
            AND CPType = '{cp_type}'
            ORDER BY Expiry ASC;
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            
            keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
            response_list = []
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'

                if row_dict['ExchType'] == 'D':
                    row_dict['ExchType'] = 'DERIVATIVES'
                elif row_dict['ExchType'] == 'C':
                    row_dict['ExchType'] = 'CASH'
                
                if row_dict['Expiry'] != "NA":
                    try:
                        if row_dict['Expiry']  == 0 or int(row_dict['Expiry']) == 0:
                            row_dict['Expiry'] = 0
                        else:
                            expiry_date = datetime.strptime(str(row_dict['Expiry']), '%Y%m%d')
                            row_dict['Expiry'] = expiry_date.strftime('%d-%b-%Y')
                    except:
                        row_dict['Expiry'] = 0
                response_list.append(row_dict)

        return response_list

    def post(self, request, *args, **kwargs):
        try:
            full_name = request.data.get('full_name')
            exch = request.data.get('exch')
            exch_type = request.data.get('exch_type')
            cp_type = request.data.get('cp_type')
            if not all([full_name, exch, exch_type, cp_type]):
                return JsonResponse({"error": "All fields are required"}, status=400)

            if len(full_name) < 2:
                return JsonResponse({"error": "Full name should be at least 2 characters long"}, status=400)
            
            result = self.get_scripCode_data(full_name, exch, exch_type, cp_type)
            return JsonResponse({"data": result}, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class optChainData(APIView):
    def post(self, request):
        try:
            data = request.data
            name = data.get('name').upper()
            CpType = data.get('cpType')
            StrikeRate = data.get('strikeRate')
            Expiry = data.get('expiry')
            exch = data.get('exch')
            exch_type = data.get('exchType')

            if not name or not CpType or StrikeRate is None:
                return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

            # Construct the SQL query
            query = f"""
            SELECT * FROM (
                SELECT Name, StrikeRate FROM scripbook WHERE Exch = '{exch}' AND ExchType = '{exch_type}' AND CpType='{CpType}' AND UPPER(Name) LIKE '{name} %' AND StrikeRate < {StrikeRate} AND Expiry= {Expiry} ORDER BY StrikeRate DESC LIMIT 10
            ) AS t1
            UNION ALL
            SELECT * FROM (
                SELECT Name, StrikeRate FROM scripbook WHERE Exch = '{exch}' AND ExchType = '{exch_type}' AND CpType='{CpType}' AND UPPER(Name) LIKE '{name} %' AND StrikeRate >= {StrikeRate} AND Expiry= {Expiry} ORDER BY StrikeRate ASC LIMIT 11
            ) AS t2
            ORDER BY StrikeRate ASC;
            """

            with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                result = connection.execute(text(query)).fetchall()
                keys = ["label", "StrikeRate"]
                response_list = [dict(zip(keys, row)) for row in result]
            closest_entry = min(response_list, key=lambda x: abs(x["StrikeRate"] - StrikeRate))
            for entry in response_list:
                entry["isNearest"] = entry == closest_entry

            return Response(response_list, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error" : str(e)}, status=status.HTTP_404_NOT_FOUND)
        

class optChainFullData(APIView):
    def post(self, request):
        try:
            data = request.data
            name = data.get('name').upper()
            StrikeRate = data.get('strikeRate')
            Expiry = data.get('expiry')
            exch = data.get('exch')
            exch_type = data.get('exchType')
            records_limit = data.get('recordsLimit', 20)

            if not name or StrikeRate is None:
                return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)
            

            query = f"""
            SELECT * FROM (
                SELECT * FROM scripbook WHERE Exch = '{exch}' AND ExchType = '{exch_type}' AND CpType IN ('CE', 'PE') AND UPPER(Name) LIKE '{name} %' AND StrikeRate < {StrikeRate} AND Expiry= {Expiry} ORDER BY StrikeRate DESC LIMIT {records_limit}
            ) AS t1
            UNION ALL
            SELECT * FROM (
                SELECT * FROM scripbook WHERE Exch = '{exch}' AND ExchType = '{exch_type}' AND CpType IN ('CE', 'PE') AND UPPER(Name) LIKE '{name} %' AND StrikeRate >= {StrikeRate} AND Expiry= {Expiry} ORDER BY StrikeRate ASC LIMIT {records_limit+2}
            ) AS t2
            ORDER BY StrikeRate ASC;
            """

            with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                result = connection.execute(text(query)).fetchall()
                keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
                response_list = []
                for row in result:
                    row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                    if row_dict['Exch'] == 'N':
                        row_dict['Exch'] = 'NSE'
                    elif row_dict['Exch'] == 'B':
                        row_dict['Exch'] = 'BSE'
                    else:
                        row_dict['Exch'] = 'MCX'

                    if row_dict['ExchType'] == 'D':
                        row_dict['ExchType'] = 'DERIVATIVES'
                    elif row_dict['ExchType'] == 'C':
                        row_dict['ExchType'] = 'CASH'
                    
                    if row_dict['Expiry'] != "NA":
                        try:
                            if row_dict['Expiry']  == 0 or int(row_dict['Expiry']) == 0:
                                row_dict['Expiry'] = 0
                            else:
                                expiry_date = datetime.strptime(str(row_dict['Expiry']), '%Y%m%d')
                                row_dict['Expiry'] = expiry_date.strftime('%d-%b-%Y')
                        except:
                            row_dict['Expiry'] = 0
                    response_list.append(row_dict)

            return Response(response_list, status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        

class optChainFullDataNew(APIView):
    def post(self, request):
        try:
            data = request.data
            name = data.get('name').upper()
            StrikeRate = data.get('strikeRate')
            Expiry = data.get('expiry')
            records_limit = data.get('recordsLimit', 20)

            if not name or StrikeRate is None:
                return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

            query = f"""
            select * from 
            (select t1.Exch, t1.ExchType,t1.Expiry, t1.ISIN,t1.StrikeRate,
            t1.CpType as Call, t1.Scripcode as Call_Scripcode, t1.Name as Call_Name, t1.FullName as Call_FullName, t2.CpType as Put, t2.Scripcode as Put_Scripcode,t2.Name as Put_Name,t2.FullName as Put_FullName 
            from (select * from scripbook where CpType='CE' and Name like '%{name} %' and Expiry ='{Expiry}') t1 inner join 
            (select * from scripbook where CpType='PE' and Name like '%{name} %' and Expiry ='{Expiry}' ) t2 on t1.StrikeRate=t2.StrikeRate where t1.StrikeRate<{StrikeRate} order by t1.StrikeRate desc LIMIT {records_limit}) as temp1
            union all
            select * from 
            (select t1.Exch, t1.ExchType,t1.Expiry, t1.ISIN,t1.StrikeRate,
            t1.CpType as Call, t1.Scripcode as Call_Scripcode, t1.Name as Call_Name, t1.FullName as Call_FullName, t2.CpType as Put, t2.Scripcode as Put_Scripcode,t2.Name as Put_Name,t2.FullName as Put_FullName 
            from (select * from scripbook where CpType='CE' and Name like '%{name} %' and Expiry ='{Expiry}') t1 inner join 
            (select * from scripbook where CpType='PE' and Name like '%{name} %' and Expiry ='{Expiry}') t2 on t1.StrikeRate=t2.StrikeRate where t1.StrikeRate>={StrikeRate} order by t1.StrikeRate asc LIMIT {records_limit +1}) as temp2 order by StrikeRate
            """

            with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                result = connection.execute(text(query))
                columns = result.keys()
                data = [dict(zip(columns, row)) for row in result.fetchall()]
            return JsonResponse(data, safe=False, status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class LtpData(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        scripCode = request.data.get('scripCode', None)
        obj = CustomCache.get(ttuser_session_key)
        moswl_clients = {key: value for key, value in obj.all_accounts.items() if getattr(value, 'Broker', None) == 'MOSWAL'}
        moswl_client = next(iter(moswl_clients.values()), None)
        if moswl_client:
            res =  moswl_client.get_ltp_data_v2(moswl_client.userid, "NSE", scripCode)
            if res['status'] == 'SUCCESS' and (res['data']['ltp'] is not None and res['data']['ltp'] != 0):
                ltp= round(res['data']['ltp'] / 100, 2) if res['data']['ltp'] is not None else None
                print(f'Symbol is NSE and ltp is {ltp}') 
            else:
                res =  moswl_client.get_ltp_data_v2(moswl_client.userid, "BSE", scripCode)
                ltp = round(res['data']['ltp'] / 100, 2) if res['data']['ltp'] is not None else None
                print(f'Symbol is BSE and ltp is {ltp}') 
            return JsonResponse({'message': 'SUCCESS', 'ltp':ltp}, status=200)
        else:
            print("No MOSWL clients found in all_accounts")
            return JsonResponse({'message': 'FAILED', 'ltp':0}, status=200)
        

class OTP(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            CustomCache.delete(ttuser_session_key) if CustomCache.get(ttuser_session_key) else None
            obj_icii = MultiBrokerHandler(request.data)
            data = request.data
            obj_data_resp = obj_icii.login()
            CustomCache.set(ttuser_session_key, obj_icii)
            if obj_data_resp:
                returning_resp = {'message': "Logged in", 'data': [obj_data_resp], 'error': False, 'status': 'success',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=201)
            returning_resp = {'message': "NA", 'data': [obj_data_resp], 'error': False, 'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=201)
        except Exception:
            err = traceback.format_exc()
            print(err)
            returning_resp = {'message': err, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=500)


class GetAccessToken(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get(self, request, client_id):
        try:
            cached_data = CustomCache.get(ttuser_session_key)

            if not cached_data.all_accounts:
                return Response({'message': 'Session Expired'}, status=status.HTTP_400_BAD_REQUEST)

            if client_id not in cached_data.all_accounts:
                return Response({'message': 'Client ID not found'}, status=status.HTTP_400_BAD_REQUEST)

            if cached_data.all_accounts[client_id].Broker not in ['SHAREKHAN', 'ANGELONE', 'ICICI','MOSWAL', 'IIFL']:
                return Response({'message': 'Client ID not related to SHAREKHAN, ANGELONE, ICICI, MOSWAL, IIFL'}, status=status.HTTP_400_BAD_REQUEST)

            access_token = cached_data.all_accounts[client_id].get_access_token_for_websocket()
            return Response({'message': 'Access Token Generated', 'data': access_token}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'message': 'Something went wrong', 'data': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class getCurrentFuturesSymbol(APIView):
    def get(self, request):
        exchange_mapping = {
            'MCX': 'M',
            'NSE': 'N',
            'BSE': 'B'
        }

        exchange = 'MCX'
        if exchange in ['NSEFO', 'BSEFO', 'MCX']:
            exchangeType = 'D'
        elif exchange in ['NSE', 'BSE']:
            exchangeType = 'C'

        exchange_code = exchange_mapping.get(exchange)

        ticker ='CRUDEOIL1!'
        full_name = ticker.replace('1!', '')
        query = f"""
            SELECT * FROM scripbook 
            WHERE Exch = '{exchange_code}'
            AND ExchType = '{exchangeType}'
            AND CpType = 'XX'
            AND Name LIKE '{full_name}%';
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            
            keys = ["index", "Exch", "ExchType", "Scripcode", "Name", "Series", "Expiry", "CPType", "StrikeRate", "ISIN", "LotSize", "FullName"]
            response_list = [dict(zip(keys, ((value if value is not None else "NA") for value in row))) for row in result]
        
        current_date = datetime.now().date()
        nearest_expiry = min(response_list, key=lambda x: abs(datetime.strptime(str(x["Expiry"]), "%Y%m%d").date() - current_date))
        nearest_expiry_data = {
            "Name": nearest_expiry["Name"],
            "Scripcode": nearest_expiry["Scripcode"],
            "Expiry": nearest_expiry["Expiry"]
        }
        
        return Response({'data': nearest_expiry_data}, status=status.HTTP_200_OK)
    

class AllLoginUsers(APIView):
    def get(self,request):
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            return Response({'message': 'Session Expired (Object not found in cache)'}, status=status.HTTP_400_BAD_REQUEST)
        if not obj.all_accounts:
             return Response({'message': 'Session Expired (No active accounts found)'}, status=status.HTTP_400_BAD_REQUEST)
        
        obj_data_resp = obj.checkAllClientsLoginStatus()
        return Response({"message" : "Success", "data": obj_data_resp}, status=status.HTTP_200_OK)
    

class getIIFLSMCAccount(APIView):
    def get(self,request):
        obj = CustomCache.get(ttuser_session_key)
        all_accounts = obj.all_accounts
        response_data = {
            "SMC": [],
            "IIFL": []
        }

        for client_code, client_obj in all_accounts.items():
            if client_obj.Broker == "SMC":
                response_data["SMC"].append({
                    "client_code": client_code,
                    "apiKey": client_obj.apiKey,
                    "secretKey": client_obj.secretKey,
                    "token" : client_obj.token
                })
            elif client_obj.Broker == "IIFL":
                response_data["IIFL"].append({
                    "client_code": client_code,
                    "apiKey": client_obj.apiKey,
                    "secretKey": client_obj.secretKey,
                    "token" : client_obj.token,
                    "connectionString" : client_obj.connectionString,
                    "uniqueKey" : client_obj.uniqueKey
                })
        return Response({"message": "Success", "data": response_data}, status=status.HTTP_200_OK)

class futureExpiryList(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    

    def get_scripCode_data(self, full_name, exch, exch_type, cp_type):
        today = int(datetime.today().strftime("%Y%m%d"))
        expiry_filter = f" AND (Expiry IS NULL OR Expiry = 0 OR Expiry >= {today}) "

        query = f"""
            SELECT * FROM scripbook 
            WHERE Exch = '{exch}' 
            AND ExchType = '{exch_type}' 
            AND Name LIKE '{full_name} %'
            AND CPType = '{cp_type}'
            {expiry_filter}
            GROUP BY Expiry ORDER BY Expiry ASC ;
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            
            keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
            response_list = []
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'

                if row_dict['ExchType'] == 'D':
                    row_dict['ExchType'] = 'DERIVATIVES'
                elif row_dict['ExchType'] == 'C':
                    row_dict['ExchType'] = 'CASH'
                
                if row_dict['Expiry'] != "NA":
                    try:
                        if row_dict['Expiry']  == 0 or int(row_dict['Expiry']) == 0:
                            row_dict['Expiry'] = 0
                        else:
                            expiry_date = datetime.strptime(str(row_dict['Expiry']), '%Y%m%d')
                            row_dict['Expiry'] = expiry_date.strftime('%d-%b-%Y')
                    except:
                        row_dict['Expiry'] = 0
                response_list.append(row_dict)

        return response_list

    def post(self, request, *args, **kwargs):
        try:
            full_name = request.data.get('full_name')
            exch = request.data.get('exch')
            exch_type = request.data.get('exch_type')
            cp_type = request.data.get('cp_type')
            if not all([full_name, exch, exch_type, cp_type]):
                return JsonResponse({"error": "All fields are required"}, status=400)

            if len(full_name) < 2:
                return JsonResponse({"error": "Full name should be at least 2 characters long"}, status=400)
            
            result = self.get_scripCode_data(full_name, exch, exch_type, cp_type)
            return JsonResponse({"data": result}, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        

class optionExpiryList(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    

    def get_scripCode_data(self, full_name, exch_type):
        query = f"""
            SELECT * FROM scripbook 
            WHERE ExchType = '{exch_type}'
            AND CpType IN ('CE', 'PE')
            AND Name LIKE '{full_name} %'
            GROUP BY Expiry ORDER BY Expiry ASC;
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
            response_list = []
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'

                if row_dict['ExchType'] == 'D':
                    row_dict['ExchType'] = 'DERIVATIVES'
                elif row_dict['ExchType'] == 'C':
                    row_dict['ExchType'] = 'CASH'
                
                if row_dict['Expiry'] != "NA":
                    try:
                        if row_dict['Expiry']  == 0 or int(row_dict['Expiry']) == 0:
                            row_dict['Expiry'] = 0
                        else:
                            expiry_date = datetime.strptime(str(row_dict['Expiry']), '%Y%m%d')
                            row_dict['Expiry'] = expiry_date.strftime('%d-%b-%Y')
                    except:
                        row_dict['Expiry'] = 0
                response_list.append(row_dict)

        return response_list
    
    def get_scripCode_data_with_exch(self, full_name, exch_type, exch):
        query = f"""
            SELECT * FROM scripbook 
            WHERE ExchType = '{exch_type}'
            AND Exch == '{exch}'
            AND CpType IN ('CE', 'PE')
            AND Name LIKE '{full_name} %'
            GROUP BY Expiry ORDER BY Expiry ASC;
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
            response_list = []
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'

                if row_dict['ExchType'] == 'D':
                    row_dict['ExchType'] = 'DERIVATIVES'
                elif row_dict['ExchType'] == 'C':
                    row_dict['ExchType'] = 'CASH'
                
                if row_dict['Expiry'] != "NA":
                    try:
                        if row_dict['Expiry']  == 0 or int(row_dict['Expiry']) == 0:
                            row_dict['Expiry'] = 0
                        else:
                            expiry_date = datetime.strptime(str(row_dict['Expiry']), '%Y%m%d')
                            row_dict['Expiry'] = expiry_date.strftime('%d-%b-%Y')
                    except:
                        row_dict['Expiry'] = 0
                response_list.append(row_dict)

        return response_list

    def post(self, request, *args, **kwargs):
        try:
            full_name = request.data.get('full_name')
            exch_type = request.data.get('exch_type')
            exch = request.data.get('exch')
            if not all([full_name, exch_type]):
                return JsonResponse({"error": "All fields are required"}, status=400)

            if len(full_name) < 2:
                return JsonResponse({"error": "Full name should be at least 2 characters long"}, status=400)
            if not exch:
                result = self.get_scripCode_data(full_name, exch_type)
                return JsonResponse({"data": result}, status=200)
            else:
                result = self.get_scripCode_data_with_exch(full_name, exch_type, exch)
                return JsonResponse({"data": result}, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        

class getStockCode(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get_scripbook_data(self, full_name, exch_type=None, search_type_code=None):
        searchString = None
        if(search_type_code==1):
            searchString = f'{full_name}%' #start with search
        elif(search_type_code==2):
            searchString = f'%{full_name}%' # contains 
        else:
            searchString =full_name


        today = int(datetime.today().strftime("%Y%m%d"))
        expiry_filter = f" AND (Expiry IS NULL OR Expiry = 0 OR Expiry >= {today}) "


        if exch_type:
            query = f"SELECT * FROM scripbook WHERE upper(ExchType) = '{exch_type.upper()}' AND upper(Name) LIKE '{searchString.upper()}' {expiry_filter} ORDER BY Exch DESC, Expiry ASC, StrikeRate ASC;"
        else:
            query = f"SELECT * FROM scripbook WHERE upper(Name) LIKE '{searchString.upper()}' {expiry_filter} ORDER BY Exch DESC, Expiry ASC, StrikeRate ASC;"

        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()

            keys = ["index", "Exch", "ExchType", "Scripcode", "label", "Series", "Expiry", "CPType", "StrikeRate", "symbolName", "LotSize", "value"]
            response_list = []
            
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                
                index_prefixes = ("NIFTY", "BANKNIFTY", "SENSEX", "FINNIFTY")
                
                label = row_dict.get("label", "")
                if label.startswith(index_prefixes) and label.endswith(".00"):
                    label = label[:-3]  # Strip ".00" only for these
                row_dict["label"] = label
                
                value = row_dict.get("value", "")
                if label.startswith(index_prefixes) and isinstance(value, str) and value.endswith(".00"):
                    value = value[:-3]
                
                row_dict["value"] = value
                
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'
                response_list.append(row_dict)
        return response_list
    

    def post(self, request, *args, **kwargs):
        try:
            full_name = request.data.get('full_name')
            exch_type = request.data.get('exch_type')
            search_type_code = request.data.get('search_type_code')  or 1
            if len(full_name) < 2:
                return JsonResponse({"error": "Full name should be at least 2 characters long"}, status=400)
            
            result = self.get_scripbook_data(full_name, exch_type,search_type_code)
            return JsonResponse({"data": result}, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class getStockCodeGroupByForD(APIView):
    def get_scripbook_data(self, full_name):
        query = f"""
            SELECT 
                Exch,
                substr(Name, 1, instr(Name, ' ') - 1) AS first_name
                
            FROM 
                Scripbook
            WHERE
                ExchType = 'D' AND Name LIKE '{full_name}%'
            GROUP BY 
                first_name, Exch;

        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            keys = ["Exch", "label"]
            response_list = []
            for row in result:
                row_dict = dict(zip(keys, ((value if value is not None else "NA") for value in row)))
                if row_dict['Exch'] == 'N':
                    row_dict['Exch'] = 'NSE'
                elif row_dict['Exch'] == 'B':
                    row_dict['Exch'] = 'BSE'
                else:
                    row_dict['Exch'] = 'MCX'
                response_list.append(row_dict)
        return response_list
        

    def post(self, request, *args, **kwargs):
        try:
            full_name = request.data.get('full_name')
            if len(full_name) < 2:
                return JsonResponse({"error": "Full name should be at least 2 characters long"}, status=400)
            
            result = self.get_scripbook_data(full_name)
            return JsonResponse({"data": result}, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    
@api_view(['GET'])
def get_watchlist_by_user(request, userId):
    try:
        print("User Id :", userId)        
        # Fetch watchlists for the given userId
        watchlists = WatchlistMaster.objects.filter(userId=userId)
        
        # Check if the QuerySet is empty
        if not watchlists.exists():
            return Response({"detail": "No watchlists found for the given user ID."}, status=status.HTTP_404_NOT_FOUND)
        
        # Serialize the data
        serializer = WatchlistMasterSerializer(watchlists, many=True)
        
        # Return serialized data with HTTP 200 status
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    except Exception as e:
        # Catch any unexpected exceptions
        return Response({"detail": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET', 'POST'])
def watchlist_master_list_create(request):
    if request.method == 'GET':
        watchlists = WatchlistMaster.objects.all()
        serializer = WatchlistMasterSerializer(watchlists, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = WatchlistMasterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def watchlist_master_detail(request, pk):
    try:
        watchlist = WatchlistMaster.objects.get(pk=pk)
    except WatchlistMaster.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = WatchlistMasterSerializer(watchlist)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = WatchlistMasterSerializer(watchlist, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        watchlist.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET', 'POST'])
def watchlist_details_list_create(request):
    if request.method == 'GET':
        details = WatchlistDetails.objects.all()
        serializer = WatchlistDetailsSerializer(details, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = WatchlistDetailsSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def watchlist_details_detail(request, pk):
    try:
        detail = WatchlistDetails.objects.get(pk=pk)
    except WatchlistDetails.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = WatchlistDetailsSerializer(detail)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = WatchlistDetailsSerializer(detail, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        detail.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
def watchlist_details_by_master(request, watchlist_id):
    try:
        master = WatchlistMaster.objects.get(pk=watchlist_id)
    except WatchlistMaster.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    details = master.details.all()
    serializer = WatchlistDetailsSerializer(details, many=True)
    return Response(serializer.data)




from client.models import ProxyConfig

class ToggleProxyMandatoryView(APIView):
    def post(self, request):
        try:
            # get or create single config row
            config, _ = ProxyConfig.objects.get_or_create(id=1)

            action = request.data.get("action")

            if action == "toggle":
                config.is_mandatory = not config.is_mandatory
            elif action in ["true", "True", True]:
                config.is_mandatory = True
            elif action in ["false", "False", False]:
                config.is_mandatory = False
            else:
                return Response(
                    {"error": "Invalid action. Use 'toggle', true, or false."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            config.save()

            return Response({
                "proxy_mandatory": config.is_mandatory
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
