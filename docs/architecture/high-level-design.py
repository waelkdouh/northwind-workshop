# /// script
# requires-python = ">=3.10"
# dependencies = ["diagrams>=0.25.1"]
# ///
"""High-level design diagram of Order Desk on Azure (release azure-r1).

How to run (Graphviz must be installed, for example `brew install graphviz`):

    python3 -m venv .venv-diagrams && .venv-diagrams/bin/pip install "diagrams>=0.25.1"
    .venv-diagrams/bin/python docs/architecture/high-level-design.py

(`uv run --with "diagrams>=0.25.1" python docs/architecture/high-level-design.py` also works.)

It writes high-level-design.png and high-level-design.svg next to this script,
whatever the current directory is (ES-38, ES-08).

Sources shown in the picture: BR-04, BR-13, NFR-01, NFR-03, NFR-04, NFR-05, NFR-06,
C-01, C-03, C-04, CS-10, CS-11, ES-20, ES-21, ES-23, ES-25, ES-26. Names follow ES-23
for the production (prd) environment; the test (tst) environment has the same shape
with `tst` in the names and smaller sizes (see low-level-design.md).
"""

from pathlib import Path

from embed_svg_icons import embed_icons

from diagrams import Cluster, Diagram, Edge
from diagrams.azure.appservices import AppServices
from diagrams.azure.compute import FunctionApps
from diagrams.azure.databases import SQLDatabase
from diagrams.azure.identity import AzureActiveDirectory
from diagrams.azure.managementgovernance import Alerts
from diagrams.azure.monitor import ApplicationInsights, LogAnalyticsWorkspaces
from diagrams.azure.network import VirtualNetworkGateways
from diagrams.azure.security import KeyVaults
from diagrams.azure.storage import BlobStorage
from diagrams.generic.network import Firewall
from diagrams.generic.storage import Storage
from diagrams.onprem.client import Users
from diagrams.onprem.compute import Server
from diagrams.onprem.database import Mssql

# Output files sit next to this script, so the script works from any directory.
OUTPUT = Path(__file__).resolve().parent / "high-level-design"

GRAPH_ATTR = {
    "dpi": "110",
    "nodesep": "0.8",
    "ranksep": "1.4",
    "pad": "0.6",
    "fontsize": "24",
    "labelloc": "t",
    "splines": "spline",
}
NODE_ATTR = {"fontsize": "12"}
EDGE_ATTR = {"fontsize": "11"}

SIGN_IN = "#1f6feb"
DATA = "#2e7d32"
FILES = "#c2410c"
ONE_OFF = "#7c3aed"
OPS = "#6b7280"

with Diagram(
    "Order Desk on Azure - high-level design (azure-r1) - production shown, test is the same shape",
    filename=str(OUTPUT),
    outformat=["png", "svg"],
    show=False,
    direction="LR",
    graph_attr=GRAPH_ATTR,
    node_attr=NODE_ATTR,
    edge_attr=EDGE_ATTR,
):
    staff = Users("Order Desk staff\n(38 + about 45 users,\n60 at peak, CS-03)")

    with Cluster("Northwind Microsoft Entra ID tenant (NFR-04)"):
        entra = AzureActiveDirectory("Microsoft Entra ID\nstaff sign-in and groups\n(group assignment required)")

    # Titles of the two outer clusters are right-justified: the sign-in edge to Entra ID
    # crosses their top-left, so a left title would sit under the edge label.
    with Cluster(
        "Azure subscription - prd - France Central, EU only (NFR-03, ES-20)",
        graph_attr={"labeljust": "r"},
    ):
        with Cluster("Resource group rg-nw-orderdesk-prd-frc"):
            # The cluster title is right-justified and short, so edges that leave the
            # cluster at its left and middle do not run through the title text.
            with Cluster(
                "VNet vnet-nw-orderdesk-prd-frc (10.251.0.0/16 placeholder)",
                graph_attr={"labeljust": "r"},
            ):
                web = AppServices(
                    "app-nw-orderdesk-prd-frc\nWindows App Service, 1 instance\n(BR-13, NFR-01, ES-21)"
                )
                exchange = FunctionApps(
                    "func-nw-orderdesk-xchg-prd-frc\nStockPilot exchange timers\nevery 15 min (BR-04)"
                )
                gateway = VirtualNetworkGateways(
                    "vgw-nw-orderdesk-prd-frc\nVPN gateway\n(Lyon tunnel + Antwerp tunnel)"
                )

            sql = SQLDatabase(
                "NorthwindOrders on sql-nw-orderdesk-prd-frc\nAzure SQL Database\nEntra-only sign-in, private endpoint\n(NFR-05, NFR-06, ES-25)"
            )
            blob = BlobStorage(
                "stnworderdeskprdfrc\ninvoices (read) and exchange\nfiles (staging), private endpoint"
            )
            vault = KeyVaults(
                "kv-nw-orderdesk-prd-frc\nSFTP key (read by the exchange), VPN keys\nprivate endpoint (NFR-05)"
            )

            with Cluster("Monitoring - one workspace per environment (ES-26)"):
                insights = ApplicationInsights(
                    "appi-nw-orderdesk-prd-frc\nApplication Insights\n(web telemetry, exchange run heartbeat)"
                )
                workspace = LogAnalyticsWorkspaces("log-nw-orderdesk-prd-frc\nLog Analytics workspace")
                alerts = Alerts("Alerts Mon-Sat 06:00-20:00 CET\n(NFR-01) and exchange failures")

    with Cluster("Lyon data centre - lease ends 30 June 2027 (C-01)"):
        lyon_fw = Firewall("Lyon firewall\n(site-to-site VPN)")
        lyon_sql = Mssql("NWSQL01\nSQL Server 2014 (CS-07)")
        lyon_files = Storage("NWFS01\ninvoice share 120 GB (CS-08)")

    with Cluster("Antwerp warehouse - stays on premises until 2028 (C-03)"):
        antwerp_fw = Firewall("Antwerp firewall\n(own tunnel, not via Lyon)")
        sftp = Storage("SFTP server\norders and shipments CSV (CS-10)")
        stockpilot = Server("StockPilot\nwarehouse system")

    # Staff sign-in and use.
    staff >> Edge(label="HTTPS", color=SIGN_IN) >> web
    web >> Edge(label="sign-in with Entra ID", color=SIGN_IN) >> entra

    # Order Desk data.
    web >> Edge(label="orders, audit\n(managed identity)", color=DATA) >> sql
    web >> Edge(label="invoice PDFs, read only\n(managed identity)", color=DATA) >> blob
    web >> Edge(label="secret references", color=OPS, style="dashed") >> vault

    # StockPilot exchange (BR-04).
    exchange >> Edge(label="read Confirmed orders,\nwrite shipment status", color=DATA) >> sql
    exchange >> Edge(label="stage every file\nfor replay and audit", color=DATA) >> blob
    # No edge label here: the label sat on the VNet cluster title. The vault node text
    # already says which secret the exchange reads (SFTP key).
    exchange >> Edge(color=OPS, style="dashed") >> vault
    exchange >> Edge(label="orders_*.csv out,\nshipments.csv in", color=FILES) >> gateway
    gateway >> Edge(label="dedicated IPsec tunnel\nSFTP port 22", color=FILES) >> antwerp_fw
    antwerp_fw >> Edge(color=FILES) >> sftp
    sftp >> Edge(label="files read and written on\nStockPilot's own schedule (OPEN)", color=FILES) >> stockpilot

    # One-off migration paths (releases azure-r2 and azure-r3).
    lyon_sql >> Edge(label="one-off database copy\n(Sunday window, BR-13)", color=ONE_OFF, style="bold") >> lyon_fw
    lyon_files >> Edge(label="one-off invoice copy,\nthen delta copies", color=ONE_OFF, style="bold") >> lyon_fw
    lyon_fw >> Edge(label="IPsec tunnel (temporary)", color=ONE_OFF, style="bold") >> gateway
    gateway >> Edge(label="to SQL and Blob over\nprivate endpoints", color=ONE_OFF, style="bold") >> sql

    # Monitoring.
    web >> Edge(label="telemetry", color=OPS) >> insights
    # No label on this edge: its label sat on the VNet cluster title. The Application
    # Insights node text names what the exchange sends (run heartbeat).
    exchange >> Edge(color=OPS) >> insights
    insights >> Edge(color=OPS) >> workspace
    workspace >> Edge(label="diagnostics from\nevery resource", color=OPS) >> alerts

# Graphviz links icons by absolute path; embed them so the SVG is self-contained.
embed_icons(OUTPUT.with_suffix(".svg"))
