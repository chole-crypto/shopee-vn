---
name: shopee-vn-fbs-inbound
description: >-
  End-to-end automated workflow for 电商平台 Vietnam FBS (Fulfilled by 电商平台)
  inbound replenishment for store [店铺名称] after listing
  nomination. Use when analyzing FBS inventory and monthly sales, submitting
  电商平台 Inbound Requests, creating Qianyi ERP manual orders and warehouse
  replenishment lists, filling FBS driver pickup forms, generating product
  labels, carton marks, and dispatch orders, or preparing 即时通讯工具 and [仓库负责人]
  handover messages.
---

# 电商平台 VN FBS Inbound Workflow

Automates and standardizes the 6-step Fulfilled by 电商平台 (FBS) Vietnam inbound replenishment process for store `[店铺名称]` (`[品牌名称]_vn`).

## Core Principles & Hard Gates

1. **Approval Before Any Submit/Save**: Never submit or save any 电商平台 inbound request, ERP manual order, pickup registration form, or final deliverable without explicit user approval.
2. **Low-Volume, Frequent Replenishment**: Prioritize carton multiples (`60 pcs/box` for fans, `30 pcs/box` for vacuums), skip non-selling or well-stocked SKUs, and avoid overstocking.
3. **Warehouse Readiness Gate**: Before sending Step 5 labeling files and instructions to [仓库负责人] (`@[仓库负责人]`), always remind the user to confirm with the warehouse that the goods for the ERP order are ready.
4. **Full Reference**: Consult [workflow-details.md](./references/workflow-details.md) for all store IDs, ERP fields, carton specs, NAS paths, file naming rules, and bilingual message templates.

---

## Step-by-Step Procedure

### Step 1: Infer Inbound Links, SKUs & Quantities
1. Open **店铺浏览器 > [店铺名称]** (`storeId`: `[ID]`).
2. Extract current FBS stock from `Home > Fulfilled by 电商平台 > Inventory > Current Inventory` (expand all `More (X Variations)`).
3. Extract previous month's sales from `Home > Business Insights > Product > Product Performance` (`Data Period > By Month`, e.g., `2026.11 (GMT+07)`).
4. Merge into an audit table (`Link | SKU | Last Month Sales | Daily Avg | Sellable | Pending | DOC | Suggested Inbound Qty`) using carton multiples.
5. **Gate**: Present the table to the user and wait for explicit approval before Step 2.

### Step 2: Submit 电商平台 FBS Inbound Request
1. Navigate to `Home > Fulfilled by 电商平台 > Inbound > New Inbound Request`.
2. Fill: `Inbound Warehouse = VNS`, `Add Variations` (approved SKUs & quantities), `Expected Coverage Days`, `Shipping Method = Dropoff`, `Expected Inbound Time = next Monday` (buffer for warehouse labeling; FBS staff are off on weekends).
3. **Gate**: Show form summary/screenshot for user approval before clicking Submit. Record the generated `Request ID` (`FBSINVN...`).

### Step 3: Warehouse Stocking (Qianyi ERP + Replenishment List)
1. **Qianyi ERP Manual Order** (`[外部链接]` -> `订单 > 订单管理 > 待审核 > 新增`):
   - Set `平台订单` = 电商平台 `Request ID`, recipient = `FBS` (`Đồng Nai / Xã Tân Phú / 76806`), physical SKUs (`J + Model + Color`, check `仅看有库存`), warehouse = `越南仓`, carrier = `GWMS-CARRIER-STD`.
   - **Gate**: Confirm with user before saving and before approving (`审核`). Record the ERP order number (e.g., `S26...`).
2. **Replenishment List Excel**:
   - Generate `Replenishment List <MM.DD>.xlsx` (`SKU | Box registry | quantity | Number of boxes`), referencing `[内部共享路径] 品牌产品资料` if carton specs are missing.
   - Provide the Excel file + ERP order number + the standard warehouse group stocking message (asking when stock will be ready) for the user to send to the warehouse group.

### Step 4: Coordinate with FBS Staff & Submit Pickup Form
1. Draft short, casual English messages for 即时通讯工具 group `FBS Prem x HKD Lê Huy Quyết` (ask to approve the `Request ID` and confirm pickup date).
2. Once `Approved`, note `ASN ID` (`INVNS...`) from `Home > Fulfilled by 电商平台 > Inbound > Approved`.
3. Fill the FBS pickup form (`[平台服务域名]` default link in `references/workflow-details.md`; **always ask the user each run whether the form link has changed before using the default**) using seller contact, `[入库仓库]`, `HA/ Home Appliance/ Điện Gia Dụng`, `Request ID` + `ASN ID`, total SKUs/pcs/cartons, calculated total weight (KG) and CBM from NAS specs, agreed pickup date, and `My Addresses`.
4. **Gate**: Get user approval before submitting the form, then draft a brief English confirmation message for 即时通讯工具.

### Step 5: Labels, Carton Marks, Dispatch Order & Archive
**Prerequisite**: Only execute after Step 2/4 is `Approved`.
1. **Download from 电商平台 Inbound Request Details**:
   - `Print Barcode` (retrieve from `Task Center` -> `Print_Barcode_*.pdf`).
   - `More > Export (.pdf)` -> `ASN_INVNS*.pdf`.
2. **Product Labels (`标签<MM.DD>.docx` & `.pdf`)**:
   - One label per unique `电商平台 SKU ID` (reuse existing pages from historical `标签*.docx` when available, or build from template with `2cm × 2cm` QR code + numeric suffix after `_`).
   - Cross-verify QR code, numeric suffix, model, and color against `ASN_*.pdf` and `Print_Barcode_*.pdf`. Remove any trailing blank pages.
3. **Carton Marks (`箱唛<MM.DD>.xlsx`)**:
   - One sheet per carton (`PO ID`, `ASN ID`, `SKU Name`, `SKU ID`, `Qty`, `Box ID` as `i/N`).
   - Sheet naming follows ASN `STT` order (`1, 2, 3...`); multi-carton SKUs use `4（1）`, `4（2）`.
4. **Dispatch Order (`Phiếu xuất kho - <ASN_ID>.xlsx` — New PXK with QR Codes)**:
   - Use 电商平台's updated PXK format (either the daily 即时通讯工具 OA bot/email file or generated via 电商平台's PO-to-PXK tool `[外部链接]` by uploading `ASN_<ASN_ID>.pdf`, filling `SL giao thực tế` and `SL tròn thùng`, and exporting `.xlsx`; if automated upload is blocked by the nested GAS cross-origin iframe, ask the user to click `Chọn file phiếu PO`).
   - Fill Seller info (`D12`: warehouse address, `D13`: contact & phone), leave Driver cells (`K7`, `K9`, `K10`) blank until Step 6, and replace `_xlfn.IMAGE(...)` QR formulas on `Template PXK` (`L1`, ASN QR) and `Tem Kiện` (`B8`, `B18`, ... SKU QRs) with embedded local PNG images so Excel/WPS prints all QR codes offline.
5. **Archive & Handover**:
   - After user review, store all files in `[本地路径] <MM.DD>\`.
   - **Warehouse Readiness Gate**: Remind user to confirm warehouse stock is ready before sending `ASN_*.pdf`, `标签*.pdf`, and `箱唛*.xlsx` with the [仓库负责人] labeling message (including ERP order number).

### Step 6: Day-Before Driver Coordination & Dispatch
1. Ask [仓库负责人] (`@[仓库负责人]`) in Chinese whether labeling and carton marking are complete.
2. Ask FBS staff in 即时通讯工具 (provide both English and Chinese versions) for tomorrow's driver details (name, phone, license plate, pickup time).
3. Once driver details arrive, fill `Tên tài xế` (`K7`), `Biển số xe` (`K9`), and `Số điện thoại` (`K10` as text) in `Phiếu xuất kho - <ASN_ID>.xlsx` (and verify embedded ASN & SKU QR codes render cleanly).
4. Provide updated `Phiếu xuất kho - <ASN_ID>.xlsx` + `ASN_*.pdf` + [仓库负责人] dispatch message (print `Template PXK` 3 copies each and `Tem Kiện` as needed, and arrange loading).
