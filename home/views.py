import json
from collections import Counter
from dotenv import load_dotenv
load_dotenv()
from django.conf import settings
import gspread
import uuid
from django.shortcuts import render
from django.http import JsonResponse
import os
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from google.oauth2 import service_account


# Path to Google Service Account credentials
CREDENTIALS_FILE = os.path.join(settings.BASE_DIR, "creds.json")
# Google Drive Folder ID
FOLDER_ID = os.getenv("FOLDER_ID")
SHEET_URL = os.getenv("SHEET_URL")
wks_name = os.getenv("wks_name")
# Google Sheet URL

def get_google_sheet(sheet_name):
    """Connects to Google Sheets and returns a worksheet."""
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = service_account.Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=scope)
    client = gspread.authorize(creds)
    sheet = client.open_by_url(SHEET_URL)
    return sheet.worksheet(sheet_name)


# def get_dropdown_data(party_name_selected=None, invoice_no_selected=None):
#     """Fetches dropdown data from Google Sheets."""
#     worksheet = get_google_sheet(wks_name)
#     records = worksheet.get_all_records()
#
#     party_names = set()  # Store unique party names
#     invoice_nos = []
#     party_challan_dts = []
#     grn_nos = []
#     grn_dts = []
#     purchase_order_nos = []
#     reached_qtys = []
#     item_names = []
#     ums = []
#     # print("Selected Option :",option)
#
#     # Step 1: Populate party names and filter invoice numbers
#     for row in records:
#
#         party_name = row.get("Supplier Name")
#         party_names.add(party_name)
#
#         if party_name_selected and party_name_selected == party_name:
#             invoice_no = str(row.get("Party Challan No."))
#             if invoice_no:
#                 invoice_nos.append(invoice_no)
#
#         # invoice_no = str(row.get("Party Challan No."))
#         # invoice_nos.append(invoice_no)
#         # if invoice_no_selected and invoice_no_selected == invoice_no:
#         #
#         #     party_name = row.get("Supplier Name")
#         #     if party_name:
#         #         party_names.add(party_name)
#
#     # Step 2: Get the correct Party Challan Date for selected invoice
#     for row in records:
#         if (
#                 party_name_selected == row.get("Supplier Name")
#                 and invoice_no_selected == str(row.get("Party Challan No."))
#         ):
#             party_challan_dt = row.get("Party Challan Date")
#             if party_challan_dt:
#                 party_challan_dts.append(party_challan_dt)
#             grn_no = row.get("Grn Number")
#             if grn_no:
#                 grn_nos.append(grn_no)
#
#             grn_dt = row.get("Grn Date")
#             if grn_dt:
#                 grn_dts.append(grn_dt)
#
#             purchase_order_no = row.get("Purc Order No.")
#             if purchase_order_no:
#                 purchase_order_nos.append(purchase_order_no)
#
#             reached_qty = row.get("Reached Qty In UM")
#             if reached_qty:
#                 reached_qtys.append(reached_qty)
#             um = row.get("Um")
#             if um:
#                 ums.append(um)
#
#             item_name = row.get("Item Name")
#             if item_name:
#                 item_names.append(item_name)
#
#     return list(
#         party_names), invoice_nos, party_challan_dts, grn_nos, grn_dts, purchase_order_nos, reached_qtys, item_names, ums
def get_dropdown_data(party_name_selected=None, invoice_no_selected=None):
    """Fetches dropdown data from Google Sheets."""
    worksheet = get_google_sheet(wks_name)
    records = worksheet.get_all_records()
    party_names = set()
    invoice_nos = set()
    party_challan_dts = []
    grn_nos = []
    grn_dts = []
    purchase_order_nos = []
    reached_qtys = []
    item_names = []
    item_codes = []
    ums = []
    # Step 1: Collect all party names and invoice numbers
    for row in records:
        party_name = row.get("Supplier Name")
        invoice_no = str(row.get("Party Challan No."))
        if party_name:
            party_names.add(party_name)
        if invoice_no:
            invoice_nos.add(invoice_no)
    # Step 2: Filter based on the selection
    filtered_party_names = set()
    filtered_invoice_nos = set()

    for row in records:
        party_name = row.get("Supplier Name")
        invoice_no = str(row.get("Party Challan No."))
        # If a party name is selected, filter invoices
        if party_name_selected and party_name_selected == party_name:
            if invoice_no:
                filtered_invoice_nos.add(invoice_no)
        # If an invoice is selected, filter party names
        if invoice_no_selected and invoice_no_selected == invoice_no:
            if party_name:
                filtered_party_names.add(party_name)

    # If a party is selected, override the full invoice list
    if party_name_selected:
        invoice_nos = filtered_invoice_nos
    # If an invoice is selected, override the full party list
    if invoice_no_selected:
        party_names = filtered_party_names

    # Step 3: Get details for the selected combination
    for row in records:
        if (
            (not party_name_selected or party_name_selected == row.get("Supplier Name"))
            and (not invoice_no_selected or invoice_no_selected == str(row.get("Party Challan No.")))
        ):
            party_challan_dt = row.get("Party Challan Date")
            if party_challan_dt:
                party_challan_dts.append(party_challan_dt)
            grn_no = row.get("Grn Number")
            if grn_no:
                grn_nos.append(grn_no)
            grn_dt = row.get("Grn Date")
            if grn_dt:
                grn_dts.append(grn_dt)
            purchase_order_no = row.get("Purc Order No.")
            if purchase_order_no:
                purchase_order_nos.append(purchase_order_no)
            reached_qty = row.get("Reached Qty In UM")
            if reached_qty:
                reached_qtys.append(reached_qty)
            um = row.get("Um")
            if um:
                ums.append(um)
            item_name = row.get("Item Name")
            if item_name:
                item_names.append(item_name)
            item_code = row.get("Item Code")
            if item_code:
                item_codes.append(item_code)

    return list(party_names), list(invoice_nos), party_challan_dts, grn_nos, grn_dts, purchase_order_nos, reached_qtys, item_names, ums,item_codes


def upload_to_drive(file, file_id):
    """Uploads a file to Google Drive and returns the file URL."""
    # Authenticate using the service account credentials
    creds = service_account.Credentials.from_service_account_file(
        CREDENTIALS_FILE,
        scopes=["https://www.googleapis.com/auth/drive"]
    )

    service = build("drive", "v3", credentials=creds)
    # Convert Django file to Google API format
    file_metadata = {
        "name": f"{file_id}.pdf",  # File name in Google Drive
        "parents": [FOLDER_ID]  # Folder ID where the file should be uploaded
    }
    # Reset file pointer before reading
    file.seek(0)
    media = MediaIoBaseUpload(file, mimetype="application/pdf", resumable=False)
    # Upload the file to Google Drive
    uploaded_file = service.files().create(
        body=file_metadata,
        media_body=media,
        fields="id"
    ).execute()
    # Get the file ID
    drive_file_id = uploaded_file.get("id")

    # Set file permissions to be accessible by anyone
    service.permissions().create(
        fileId=drive_file_id,
        body={"type": "anyone", "role": "reader"},
    ).execute()

    # Generate the Google Drive link
    file_url = f"https://drive.google.com/file/d/{drive_file_id}/view"

    return file_url  # Return the shareable file link


def upload_test_certificate(uploaded_file, file_id):
    try:
        print("Uploading file to Google Drive...")
        drive_file_id = upload_to_drive(uploaded_file, file_id)  # Upload to Drive
        return JsonResponse({"message": "File uploaded successfully!", "file_id": drive_file_id})
    except Exception as e:
        print("Error uploading file:", str(e))
        return JsonResponse({"error": str(e)}, status=500)

    # return JsonResponse({"error": "No file uploaded"}, status=400)


def index(request):
    party_name_selected = request.POST.get("party_name") if request.method == "POST" else None
    invoice_no_selected = request.POST.get("invoice_no") if request.method == "POST" else None

    party_names, invoice_nos, party_challan_dts, grn_nos, grn_dts, purchase_order_nos, challen_qtyes, item_names, ums ,item_codes= get_dropdown_data(
        party_name_selected, invoice_no_selected)
    matching_records = []
    len_party_name = len(party_names)
    invoice_counts = dict(Counter(invoice_nos))
    total_invoice_count = sum(invoice_counts.values())
    # print("challen_qtyes:", challen_qtyes)
    print("Item_names:", item_names)

    context = {
        'party_names': party_names,
        'party_name_selected': party_name_selected,
        'len_party_name': len_party_name,
        # 'invoice_nos': invoice_nos,
        'invoice_nos': invoice_counts,  # Pass the dictionary instead of a list
        # "invoice_counts":invoice_counts,
        'invoice_no_selected': invoice_no_selected,
        'party_challan_dts': party_challan_dts,
        'total_invoice_count': total_invoice_count,
        'matching_records': matching_records,
        'item_names': item_names,
        'grn_data': list(zip(party_challan_dts, grn_nos, grn_dts, purchase_order_nos, challen_qtyes, item_names, ums,item_codes)),
        # Zip data in Python
    }

    return render(request, 'index.html', context)


def test(request):
    file_link = None
    uploaded_file = None
    item_names = None

    if request.method == "POST":
        unique_id = str(uuid.uuid4())  # Generate unique ID
        id = unique_id

        # Retrieve form data
        item_names = request.POST.getlist("item_names")
        invoice_no_selected = request.POST.getlist("invoice_no_selected")
        challan_dtS = request.POST.getlist("challan_dt")
        grn_nos = request.POST.getlist("grn_no")
        grn_dts = request.POST.getlist("grn_dt")
        po_nos = request.POST.getlist("po_no")
        challenge_qtys = request.POST.getlist("challenge_qty")
        party_names = request.POST.getlist("party_name_selected")
        ums = request.POST.getlist("um")
        item_codes = request.POST.getlist("item_code")
        uploaded_file = request.FILES.get("fileInput")

        # ✅ Validate required fields
        if not invoice_no_selected or not party_names or not uploaded_file:
            return JsonResponse(
                {"error": "Missing required fields: Invoice Number, Party Name, and File are mandatory!"}, status=400)

        if not item_names or not challan_dtS or not grn_nos or not grn_dts or not po_nos or not challenge_qtys or not ums:
            return JsonResponse({"error": "Missing required form fields! Please fill all necessary inputs."},
                                status=400)
        if not all(item_names) or not all(invoice_no_selected) or not all(party_names):
            return JsonResponse({"error": "Form fields cannot contain empty values."}, status=400)

        # ✅ Upload file to Google Drive
        response = upload_test_certificate(uploaded_file, id)

        if response.status_code == 200:
            response_data = json.loads(response.content)
            file_link = response_data.get("file_id")  # Get the file link
            print("Uploaded File ID:", file_link)
        else:
            return JsonResponse({"error": "Error uploading file to Google Drive."}, status=500)
        # ✅ Prepare data for Google Sheet
        all_ids = [unique_id] * len(item_names)
        file_links = [file_link] * len(item_names)
        worksheet = get_google_sheet("TEST CERTIFICATE")
        # ✅ Create rows
        rows = [
            [all_id, party_name, inv_value, challan_dt, grn_no, grn_dt, po_no, challenge_qty,item_code, item.strip(), um,
              file_link]

            for all_id, party_name, inv_value, challan_dt, grn_no, grn_dt, po_no, challenge_qty,item_code, item, um, file_link in
            zip(all_ids, party_names, invoice_no_selected, challan_dtS, grn_nos, grn_dts, po_nos, challenge_qtys,
                item_names,item_codes,ums, file_links)]
        # ✅ Append rows to Google Sheet
        worksheet.append_rows(rows, value_input_option="USER_ENTERED")
        return render(request, "success.html")
    return JsonResponse({"error": "Invalid request method."}, status=405)

def success(request):
    return render("success.html")


import multiprocessing as mp
mp.freeze_support()