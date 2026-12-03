# /// script
# requires-python = ">=3.10"
# dependencies = ["diagrams>=0.25.1"]
# ///
"""Low-level design diagram: the StockPilot exchange, step by step (BR-04, C-03, CS-10).

How to run (Graphviz must be installed, for example `brew install graphviz`):

    python3 -m venv .venv-diagrams && .venv-diagrams/bin/pip install "diagrams>=0.25.1"
    .venv-diagrams/bin/python docs/architecture/low-level-design-exchange.py

(`uv run --with "diagrams>=0.25.1" python docs/architecture/low-level-design-exchange.py` also works.)

It writes low-level-design-exchange.png and low-level-design-exchange.svg next to this
script, whatever the current directory is (ES-38, ES-08).

The numbers on the arrows are the steps of the sequence in low-level-design.md section 7.
The interval (15 minutes) is an ASSUMPTION (DA-01) and a parameter: Exchange__ExportSchedule
and Exchange__ImportSchedule. Sources: BR-04, CS-10, C-03, NFR-05, NFR-08, BLK-15 to BLK-21,
US-AZ-009, US-AZ-035 to US-AZ-039.
"""

from pathlib import Path

from embed_svg_icons import embed_icons

from diagrams import Cluster, Diagram, Edge
from diagrams.azure.compute import FunctionApps
from diagrams.azure.databases import SQLDatabase
from diagrams.azure.managementgovernance import Alerts
from diagrams.azure.monitor import ApplicationInsights
from diagrams.azure.network import PrivateEndpoint, VirtualNetworkGateways
from diagrams.azure.security import KeyVaults
from diagrams.azure.storage import BlobStorage
from diagrams.generic.network import Firewall
from diagrams.generic.storage import Storage
from diagrams.onprem.compute import Server

OUTPUT = Path(__file__).resolve().parent / "low-level-design-exchange"

GRAPH_ATTR = {
    "dpi": "110",
    "nodesep": "0.8",
    "ranksep": "1.5",
    "pad": "0.6",
    "fontsize": "24",
    "labelloc": "t",
    "splines": "spline",
}
NODE_ATTR = {"fontsize": "12"}
EDGE_ATTR = {"fontsize": "11"}

EXPORT = "#c2410c"
IMPORT = "#1f6feb"
OPS = "#6b7280"

with Diagram(
    "StockPilot exchange - low-level sequence (prd names; tst uses tst and a test SFTP folder)",
    filename=str(OUTPUT),
    outformat=["png", "svg"],
    show=False,
    direction="LR",
    graph_attr=GRAPH_ATTR,
    node_attr=NODE_ATTR,
    edge_attr=EDGE_ATTR,
):
    with Cluster("Azure - prd - France Central - inside vnet-nw-orderdesk-prd-frc"):
        with Cluster("Exchange host - same App Service plan as the web app"):
            export_timer = FunctionApps(
                "func-nw-orderdesk-xchg-prd-frc\nEXPORT timer\nevery 15 min at :00 :15 :30 :45\n(Europe/Paris time)"
            )
            import_timer = FunctionApps(
                "func-nw-orderdesk-xchg-prd-frc\nIMPORT timer\nevery 15 min at :05 :20 :35 :50"
            )

        with Cluster("Private endpoints (ES-25)"):
            pe_sql = PrivateEndpoint("pep-nw-orderdesk-sql-prd-frc")
            pe_blob = PrivateEndpoint("pep-nw-orderdesk-blob-prd-frc")
            pe_kv = PrivateEndpoint("pep-nw-orderdesk-kv-prd-frc")

        sql = SQLDatabase(
            "NorthwindOrders\nOrders, OrderLines, OrderAudit,\nExchangeFile (new, DA-22)"
        )
        staging = BlobStorage(
            "stnworderdeskprdfrc\ncontainer exchange\nout/ and in/ copies of every file"
        )
        vault = KeyVaults("kv-nw-orderdesk-prd-frc\nsecret sftp-antwerp-private-key")
        gateway = VirtualNetworkGateways(
            "vgw-nw-orderdesk-prd-frc\nconnection vcn-nw-orderdesk-antwerp-prd-frc\n(dedicated IPsec tunnel, not via Lyon)"
        )

        with Cluster("Monitoring"):
            insights = ApplicationInsights("appi-nw-orderdesk-prd-frc\nevents ExchangeExportSucceeded,\nExchangeImportSucceeded")
            alerts = Alerts("Alert: no success event\nwithin 60 min (ASM-505)\nor any failed run")

    with Cluster("Antwerp warehouse - on premises (C-03)"):
        antwerp_fw = Firewall("Antwerp firewall")
        sftp = Storage("SFTP server\nout/orders_*.csv\nin/shipments.csv")
        stockpilot = Server("StockPilot\nreads out/, writes in/\non its own schedule (OPEN DO-02)")

    # Export path (Order Desk to StockPilot).
    export_timer >> Edge(label="E1 lock, finish any unfinished run,\nread Confirmed orders not yet exported", color=EXPORT) >> pe_sql
    pe_sql >> Edge(color=EXPORT) >> sql
    export_timer >> Edge(label="E2 stage orders_*.csv\n(audit copy, replay)", color=EXPORT) >> pe_blob
    pe_blob >> Edge(color=EXPORT) >> staging
    export_timer >> Edge(label="E3 SFTP key by reference", color=OPS, style="dashed") >> pe_kv
    pe_kv >> Edge(color=OPS, style="dashed") >> vault
    export_timer >> Edge(label="E4 upload orders_*.csv.part,\nrename, check size (SFTP 22)", color=EXPORT, style="bold") >> gateway
    # No edge label: "IPsec tunnel" collided with the gateway node text (now in the node text).
    gateway >> Edge(color=EXPORT, style="bold") >> antwerp_fw
    antwerp_fw >> Edge(color=EXPORT, style="bold") >> sftp
    export_timer >> Edge(label="E5 one transaction: Status Confirmed to Picking,\nExportedToStockPilot, audit row, ExchangeFile Committed", color=EXPORT) >> pe_sql

    # StockPilot side.
    sftp >> Edge(label="StockPilot reads orders,\nwrites shipments.csv", color=OPS, style="dotted") >> stockpilot

    # Import path (StockPilot to Order Desk).
    import_timer >> Edge(label="I1 list and download in/shipments.csv,\nSHA-256 hash, skip if already committed", color=IMPORT, style="bold") >> gateway
    import_timer >> Edge(label="I2 stage a copy of the file", color=IMPORT) >> pe_blob
    import_timer >> Edge(label="I3 validate, then one transaction: Shipped only for\norders still Picking, one audit row each (BLK-19)", color=IMPORT) >> pe_sql

    # Monitoring.
    export_timer >> Edge(label="E6 heartbeat event", color=OPS) >> insights
    import_timer >> Edge(label="I4 heartbeat event", color=OPS) >> insights
    insights >> Edge(color=OPS) >> alerts

# Graphviz links icons by absolute path; embed them so the SVG is self-contained.
embed_icons(OUTPUT.with_suffix(".svg"))
