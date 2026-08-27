import random, json
random.seed(42)

# category -> (direction constraint 'debit'/'credit'/'either', list of template generators)
NAMES = ["RAMESH KUMAR","PRIYA SHARMA","AMIT PATEL","SUNITA RAO","VIKRAM SINGH","ANJALI GUPTA",
         "SURESH IYER","NEHA VERMA","ROHIT MEHTA","KAVITA NAIR","AJAY DESAI","POOJA JAIN"]
HOSPITALS = ["APOLLO HOSPITAL","FORTIS HEALTHCARE","MAX HOSPITAL","AIIMS","CITY CLINIC","LIFECARE DIAGNOSTICS","MEDPLUS PHARMACY","WELLNESS CLINIC"]
LANDLORDS = NAMES
TRANSPORT = ["UBER INDIA","OLA CABS","RAPIDO","IOCL PETROL PUMP","HP PETROL PUMP","BPCL FUEL STATION","METRO RAIL RECHARGE","IRCTC"]
BANKCHG = ["NEFT CHG","IMPS CHG","ATM WDL FEE","SMS ALERT CHARGE","AMC CHARGE","CHEQUE BOOK CHARGE","PROCESSING FEE","MIN BAL CHARGE"]
SALON = ["LAKME SALON","NATURALS SALON","VLCC","URBAN CLAP SPA","YOUR HAIR STUDIO","GLOW BEAUTY PARLOUR"]
GROCERY = ["BIGBASKET","DMART","SPENCERS RETAIL","MORE SUPERMARKET","RELIANCE FRESH","LOCAL KIRANA STORE","MILKBASKET"]
FOOD = ["SWIGGY","ZOMATO","DOMINOS PIZZA","MCDONALDS","CCD CAFE","BARBEQUE NATION","PIZZA HUT"]
SCHOOLS = ["DELHI PUBLIC SCHOOL","ST XAVIERS COLLEGE","BYJUS EDUCATION","VIDYA NIKETAN SCHOOL","IIT COACHING CENTRE"]
INSURERS = ["LIC OF INDIA","HDFC LIFE INSURANCE","ICICI PRUDENTIAL","STAR HEALTH INSURANCE","BAJAJ ALLIANZ"]
LENDERS = ["HDFC BANK LOAN","SBI HOME LOAN","BAJAJ FINANCE EMI","ICICI PERSONAL LOAN","TATA CAPITAL EMI"]
COMPANIES = ["INFOSYS LTD","TCS LIMITED","WIPRO TECHNOLOGIES","ABC ENTERPRISES","GLOBAL SOLUTIONS PVT LTD","XYZ TRADERS"]
OFFICE_EQ = ["CROMA ELECTRONICS","RELIANCE DIGITAL","AMAZON LAPTOP PURCHASE","DELL COMPUTERS","HP STORE"]
OFFICE_EXP = ["OFFICE DEPOT","STATIONERY WORLD","XEROX PRINT SHOP","AMAZON OFFICE SUPPLIES"]
BUSINESS = ["CUSTOMER PAYMENT","POS SETTLEMENT","UPI COLLECTION","CLIENT INVOICE PAYMENT","RAZORPAY SETTLEMENT"]
MISC = ["XYZ SERVICES","QUICK MART","STAR ENTERPRISES","GLOBAL TRADERS","SILVER LINE ASSOCIATES","JAI HANUMAN TRADERS","SHREE BALAJI TRADING CO","OM SAI ENTERPRISES"]

def ref():
    return str(random.randint(100000000000, 999999999999))

def upi_wrap(payee):
    fmt = random.choice([
        "UPI/{ref}/{payee}/Payment",
        "UPI-{payee}-{ref}@okaxis",
        "UPI/{payee}/{ref}",
        "{payee} UPI TXN {ref}",
    ])
    return fmt.format(ref=ref()[:10], payee=payee)

def neft_wrap(payee):
    fmt = random.choice([
        "NEFT/{ref}/{payee}",
        "NEFT-{payee}-{ref}",
        "IMPS/{ref}/{payee}",
        "RTGS/{ref}/{payee}",
    ])
    return fmt.format(ref=ref()[:12], payee=payee)

def typo(s):
    s = list(s)
    for _ in range(random.randint(1,2)):
        if len(s) < 4: break
        i = random.randint(0, len(s)-2)
        s[i], s[i+1] = s[i+1], s[i]
    return "".join(s)

def noisy(s):
    if random.random() < 0.30:
        s = s.lower()
    if random.random() < 0.20:
        s = s.replace(" ", "")
    if random.random() < 0.15:
        s = s + " " + str(random.randint(1,9999))
    if random.random() < 0.32:
        # truncate to a short cryptic fragment, as real bank feeds often do
        words = s.split()
        keep = max(1, len(words)//2)
        s = " ".join(words[:keep])
    if random.random() < 0.22:
        s = typo(s)
    if random.random() < 0.18:
        # generic filler noise words that carry no category signal
        filler = random.choice(["TXN","REF","PMT","VALUE DT","AUTH","POS","CHQ NO","BRN"])
        s = filler + " " + s
    return s

CATS = []  # list of (label, type, direction, generator)

def add(label, ctype, direction, pool, wrappers=(upi_wrap, neft_wrap)):
    CATS.append((label, ctype, direction, pool, wrappers))

add("Medical Expenses", "Expense", "debit", HOSPITALS)
add("Salary Expenses", "Expense", "debit", NAMES, (neft_wrap,))
add("Salary Income", "Income", "credit", COMPANIES, (neft_wrap,))
add("Rent Expenses", "Expense", "debit", LANDLORDS)
add("Rent Income", "Income", "credit", NAMES)
add("Office Equipment", "Expense", "debit", OFFICE_EQ)
add("Office Expenses", "Expense", "debit", OFFICE_EXP)
add("Transport Expenses", "Expense", "debit", TRANSPORT)
add("Bank Charges", "Expense", "debit", BANKCHG, (lambda p: p + " " + ref()[:6],))
add("Personal Care", "Expense", "debit", SALON)
add("Household & Groceries", "Expense", "debit", GROCERY)
add("Food & Dining", "Expense", "debit", FOOD)
add("Education Expenses", "Expense", "debit", SCHOOLS)
add("Insurance Premium", "Expense", "debit", INSURERS)
add("Loan Repayment", "Liability", "debit", LENDERS, (lambda p: p + " EMI " + ref()[:8],))
add("Drawings", "Capital", "debit", ["ATM CASH WD", "SELF TRANSFER", "OWN ACCOUNT TRANSFER", "CASH WITHDRAWAL"], (lambda p: p + " " + ref()[:8],))
add("Bank Interest", "Income", "credit", ["SB INTEREST CREDIT", "SAVINGS INTEREST", "FD INTEREST CREDIT", "INTEREST CREDIT QTRLY"], (lambda p: p + " " + ref()[:6],))
add("Refund Received", "Income", "credit", ["AMAZON REFUND", "FLIPKART REFUND", "REFUND ORDER CANCELLED", "MERCHANT REFUND"], (upi_wrap,))
add("Dividend Income", "Income", "credit", ["DIVIDEND CREDIT", "EQUITY DIVIDEND", "MUTUAL FUND DIVIDEND"], (lambda p: p + " " + ref()[:8],))
add("Sales / Business Receipts", "Income", "credit", BUSINESS, (upi_wrap, neft_wrap))
ALL_NAMES_POOL = MISC + NAMES + COMPANIES
add("Uncategorized / Suspense", "Suspense", "either", ALL_NAMES_POOL)

def gen_row(label, ctype, direction, pool, wrappers):
    payee = random.choice(pool)
    wrap = random.choice(wrappers)
    desc = wrap(payee) if wrap.__code__.co_argcount == 1 else wrap(payee)
    desc = noisy(desc)
    d = direction if direction != "either" else random.choice(["debit","credit"])
    return {"desc": desc, "direction": d, "label": label}

rows = []
for label, ctype, direction, pool, wrappers in CATS:
    n = 220
    for _ in range(n):
        rows.append(gen_row(label, ctype, direction, pool, wrappers))

random.shuffle(rows)
with open("/home/claude/txn_dataset.json","w") as f:
    json.dump(rows, f)
print(len(rows), "rows generated")
print(rows[:5])
