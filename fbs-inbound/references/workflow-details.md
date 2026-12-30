# 电商平台 VN FBS Inbound — Detailed Reference & Templates

## 1. Accounts, URLs & Fixed Info

- **电商平台 Store (店铺浏览器)**: `[店铺名称]` (`storeId`: `[ID]`, Shop: `[ID]/[品牌名称]`, Seller Name: `[品牌名称]_vn`)
- **电商平台 Portals**:
  - Current Inventory: `[外部链接]`
  - Product Performance: `[外部链接]`
  - New Inbound / Approved: `Home > Fulfilled by 电商平台 > Inbound`
  - Seller Warehouse Address: `Home > Shop Setting > Address Management > My Addresses` (`[卖家仓库地址]`)
- **Qianyi ERP**: `[外部链接]`
- **即时通讯工具 Group**: `FBS Prem x HKD Lê Huy Quyết`
- **NAS Product Specs**: `[内部共享路径] 品牌产品资料`
- **Archive Root**: `[本地路径] <MM.DD>\`
- **Workflow Memory Copy**: `[本地路径]`

---

## 2. Carton Specifications & SKU Rules

- **Company SKU Rule**: `J + Model + Color` (e.g., `JF5ProGY`, `J样品DPK`, `J样品CBK`, `J样品ABK`)
- **Fan Models** (`样品D` / `F5Pro` / `FF23` / `F27`): **60 pcs/carton**
  - `F5Pro`: `60 pcs/carton`, Gross Weight `20.8 KG/carton`, Outer Box `426*356*384 mm` (`0.058 m³/carton`)
  - `样品D`: `60 pcs/carton`, Gross Weight `24.42 KG/carton`, Outer Box `40*37.5*43 cm` (`0.0645 m³/carton`)
- **Vacuum Models** (`样品C` / `样品A` / `样品B`): **30 pcs/carton**
  - `J样品ABK`: `58.5*36*44 cm`, `30 pcs/carton`
  - `J样品CBK`: `50*41*41 cm`, `30 pcs/carton`

---

## 3. Qianyi ERP Manual Order Standard Fields

- **店铺**: `[店铺名称]`
- **平台订单**: 电商平台 FBS `Request ID` (e.g., `FBSINVN2026121000164`)
- **付款方式**: `在线支付`
- **国家/地区**: `越南(VN)`
- **收件人**: `FBS`
- **邮编**: `76806`
- **省/州**: `Đồng Nai`
- **城市**: `Xã Tân Phú`
- **地址1**: `Nhà kho 2 lô KB2,kho bãi 2,đường N13`
- **发货仓库 / 物流**: `越南仓` / `GWMS-CARRIER-STD` (承运商：`GWMS-CARRIER`)

---

## 4. FBS Pickup Form (`[平台服务域名]`) Standard Fields

- **默认表单链接**（每次运行 Step 4.3 前需询问用户该链接是否更改）：
  `[外部链接]`

1. **卖家联系信息**: `[卖家代码] [联系电话]`
2. **卖家姓名**: `[品牌名称]_vn`
3. **入库仓库**: `[入库仓库]`
4. **产品类型**: `HA/ Home Appliance/ Điện Gia Dụng`
5. **入库请求 ID / ASN ID**: From `Inbound > Approved` (`FBSINVN...` / `INVNS...`)
6. **SKU 总数 / 商品总数 / 纸箱总数**: Match approved inbound request
7. **总重量 (KG) / 总 CBM (m³)**: Sum across cartons using NAS specs
8. **取车请求日期**: Agreed pickup date with FBS staff
9. **卖家仓库地址**: `[卖家仓库地址]`

---

## 5. Step 5 Archive Structure

Inside `[本地路径] <MM.DD>\`:
1. `ASN_<ASN_ID>.pdf`
2. `Print_Barcode_<timestamp>.pdf`
3. `Replenishment List <MM.DD>.xlsx`
4. `标签<MM.DD>.docx`
5. `标签<MM.DD>.pdf`
6. `箱唛<MM.DD>.xlsx`
7. `Phiếu xuất kho - <ASN_ID>.xlsx` (New PXK with embedded ASN QR + `Tem Kiện` SKU QRs; legacy `出库单<MM.DD>.xlsx` optional)

### New PXK (`Phiếu xuất kho - <ASN_ID>.xlsx`) Cell & QR Spec
- **Generator Tool**: `[外部链接]` (Guide: `[外部链接]`)
- **`Template PXK` Header Cells**:
  - `D12` (Địa chỉ xuất hàng): `[卖家仓库地址]`
  - `D13` (Số Điện Thoại): `[卖家代码] [联系电话]`
  - `K7` (Tên tài xế), `K9` (Biển số xe), `K10` (Số điện thoại, text) — filled in Step 6
- **QR Embedding**:
  - `Template PXK` (`L1`): ASN QR (`<ASN_ID>`), `189×189 px` (`1800225 EMU`)
  - `Tem Kiện` (`B8`, `B18`, `B28`, ...): SKU QRs (`A8`, `A18`, ... `<电商平台 SKU ID>`), `90×90 px` (`857250 EMU`)
  - Always replace `_xlfn.IMAGE("[外部链接]")` formulas with embedded PNGs in `xl/drawings/drawing1.xml` & `drawing2.xml` so WPS/Excel prints offline cleanly.

---

## 6. Standard Communication Templates

### Step 3 — Send to Warehouse Group (After ERP Order Approval)
- **File to attach (1)**: `Replenishment List <MM.DD>.xlsx`
- **Message**:
```text
姐，麻烦帮我安排一下FBS备货，ERP 手工单号：<ERP订单号>，大概什么时候能够备好？
```

### Step 5 — Send to [仓库负责人] (ONLY after warehouse confirms stock is ready)
- **Files to attach (3)**: `ASN_<ASN_ID>.pdf`, `标签<MM.DD>.pdf`, `箱唛<MM.DD>.xlsx`
- **Message**:
```text
陆经理，FBS安排了<M月D日>派司机过来揽货，麻烦你提前安排人贴一下箱唛和标签🌹（<总箱数>箱 <总件数>件，ERP订单号：<ERP订单号>）
注：箱唛/标签数量(根据入库单显示的数量打印)
```

### Step 6.1 — Ask [仓库负责人] if Labeling & Carton Marks Are Done
```text
@[仓库负责人] 陆经理，请问这批货（ERP订单号：<ERP订单号>）的标签和箱唛贴好了吗？
```

### Step 6.2 — Ask FBS Staff for Driver Info (Provide Both EN & CN)
- **English (send to FBS staff on 即时通讯工具)**:
```text
Hi, could you please share the driver details (driver name, phone number, license plate, and pickup time) for tomorrow's pickup (<PO ID> / <ASN ID>)? Thank you!
```
- **Chinese reference**:
```text
您好，麻烦提供一下明天提货（<PO ID> / <ASN ID>）的司机信息（司机姓名、电话、车牌号和提货时间），谢谢！
```

### Step 6.3 — Send Driver Info & Print Instructions to [仓库负责人]
- **Files to attach (2)**: `ASN_<ASN_ID>.pdf`, updated `出库单<MM.DD>.xlsx`
- **Message**:
```text
<司机信息，如：1T9 50H-124.23 Phạm Hồng Lộc [ID] 09:00>
@[仓库负责人] 陆经理，这是明天FBS提货的司机信息，麻烦你安排人搬一下货。出库单和入库单各打印三份
```
