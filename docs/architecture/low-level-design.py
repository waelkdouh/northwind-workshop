# /// script
# requires-python = ">=3.10"
# dependencies = ["diagrams>=0.25.1"]
# ///
"""Low-level design diagram of Order Desk on Azure: network, private endpoints, identities.

How to run (Graphviz must be installed, for example `brew install graphviz`):

    python3 -m venv .venv-diagrams && .venv-diagrams/bin/pip install "diagrams>=0.25.1"
    .venv-diagrams/bin/python docs/architecture/low-level-design.py

(`uv run --with "diagrams>=0.25.1" python docs/architecture/low-level-design.py` also works.)

It writes low-level-design.png and low-level-design.svg next to this script,
whatever the current directory is (ES-38, ES-08). The StockPilot exchange sequence
has its own picture: low-level-design-exchange.py.

Production (prd) names are shown (ES-23); test (tst) uses the same names with `tst` and
the address range 10.250.0.0/16. Address ranges are placeholders (ASM-509, OPN-507).
Sources: ES-20, ES-23, ES-25, ES-26, NFR-03, NFR-05, C-01, C-03, US-AZ-007 to US-AZ-009,
US-AZ-013, US-AZ-014, US-AZ-018, US-AZ-047, US-AZ-048; the resource ids R01..R36 are the
rows of the resource table in low-level-design.md.
"""

from pathlib import Path

from embed_svg_icons import embed_icons

from diagrams import Cluster, Diagram, Edge
from diagrams.azure.appservices import AppServicePlans, AppServices
from diagrams.azure.compute import FunctionApps
from diagrams.azure.databases import SQLDatabase, SQLServer
from diagrams.azure.identity import AzureActiveDirectory, ManagedIdentities
from diagrams.azure.managementgovernance import Alerts
from diagrams.azure.monitor import ApplicationInsights, LogAnalyticsWorkspaces
from diagrams.azure.network import (
    Connections,
    DNSPrivateZones,
    LocalNetworkGateways,
    PrivateEndpoint,
    PublicIpAddresses,
    VirtualNetworkGateways,
    VirtualNetworks,
)
from diagrams.azure.networking import NetworkSecurityGroups
from diagrams.azure.security import KeyVaults
from diagrams.azure.storage import BlobStorage, StorageAccounts
from diagrams.generic.network import Firewall
from diagrams.generic.storage import Storage
from diagrams.onprem.client import Users
from diagrams.onprem.compute import Server
from diagrams.onprem.database import Mssql

OUTPUT = Path(__file__).resolve().parent / "low-level-design"

GRAPH_ATTR = {
    "dpi": "110",
    "nodesep": "0.7",
    "ranksep": "1.3",
    "pad": "0.6",
    "fontsize": "24",
    "labelloc": "t",
    "splines": "spline",
}
NODE_ATTR = {"fontsize": "12"}
EDGE_ATTR = {"fontsize": "11"}

NET = "#1f6feb"
DATA = "#2e7d32"
FILES = "#c2410c"
ONE_OFF = "#7c3aed"
IDENT = "#b45309"
OPS = "#6b7280"

with Diagram(
    "Order Desk on Azure - low-level design: network, private endpoints, identities (prd names; tst is the same with tst)",
    filename=str(OUTPUT),
    outformat=["png", "svg"],
    show=False,
    direction="LR",
    graph_attr=GRAPH_ATTR,
    node_attr=NODE_ATTR,
    edge_attr=EDGE_ATTR,
):
    staff = Users("Staff browsers\n(HTTPS 443)")

    with Cluster("Microsoft Entra ID tenant"):
        entra = AzureActiveDirectory("Entra ID\nenterprise app: assignment required\ngroups sg-nw-orderdesk-staff")

    with Cluster("Lyon data centre - temporary (C-01)"):
        lyon_fw = Firewall("Lyon firewall\n(IPsec peer, OPN-507)")
        lyon_sql = Mssql("NWSQL01 (CS-07)\nmigration source")
        lyon_files = Storage("NWFS01 (CS-08)\ninvoice source")
        lyon_hosts = Server("Migration workstation and NWFS01\nhosts-file entries for private names")

    with Cluster("Antwerp warehouse - stays (C-03)"):
        antwerp_fw = Firewall("Antwerp firewall\n(IPsec peer, OPN-507)")
        antwerp_sftp = Storage("SFTP server\nport 22 (CS-10)")

    with Cluster("Azure - prd - subscription sub-nw-orderdesk-prd - France Central"):
        with Cluster("Resource group rg-nw-orderdesk-prd-frc"):
            with Cluster("vnet-nw-orderdesk-prd-frc  10.251.0.0/16 (placeholder, ASM-509)"):
                vnet = VirtualNetworks("vnet-nw-orderdesk-prd-frc\nAzure-provided DNS")

                with Cluster("GatewaySubnet 10.251.255.0/27 (no NSG allowed)"):
                    gateway = VirtualNetworkGateways("vgw-nw-orderdesk-prd-frc\nVpnGw1AZ, route-based")

                with Cluster("snet-nw-orderdesk-web-prd-frc 10.251.1.0/26 - delegated to App Service"):
                    nsg_web = NetworkSecurityGroups("nsg-nw-orderdesk-web-prd-frc")
                    plan = AppServicePlans("asp-nw-orderdesk-prd-frc\nWindows P1v3, 1 instance")
                    web = AppServices("app-nw-orderdesk-prd-frc\nEasy Auth + Entra\nVNet integration (outbound)")
                    func = FunctionApps("func-nw-orderdesk-xchg-prd-frc\nsame plan, VNet integration")

                with Cluster("snet-nw-orderdesk-pe-prd-frc 10.251.2.0/27 - private endpoints"):
                    nsg_pe = NetworkSecurityGroups("nsg-nw-orderdesk-pe-prd-frc")
                    pe_sql = PrivateEndpoint("pep-nw-orderdesk-sql-prd-frc\nsqlServer, 1433")
                    pe_blob = PrivateEndpoint("pep-nw-orderdesk-blob-prd-frc\nblob, 443")
                    pe_host = PrivateEndpoint("pep-nw-orderdesk-fnhost-prd-frc\nblob, 443")
                    pe_kv = PrivateEndpoint("pep-nw-orderdesk-kv-prd-frc\nvault, 443")

            with Cluster("VPN resources at resource-group level"):
                gw_ip = PublicIpAddresses("pip-nw-orderdesk-vgw-prd-frc\nStandard, static, zone-redundant")
                lgw_lyon = LocalNetworkGateways("lgw-nw-orderdesk-lyon-prd-frc")
                lgw_antwerp = LocalNetworkGateways("lgw-nw-orderdesk-antwerp-prd-frc")
                cn_lyon = Connections("vcn-nw-orderdesk-lyon-prd-frc\nkey in Key Vault")
                cn_antwerp = Connections("vcn-nw-orderdesk-antwerp-prd-frc\nkey in Key Vault")

            with Cluster("Private DNS zones linked to the virtual network"):
                dns_sql = DNSPrivateZones("privatelink.database.windows.net")
                dns_blob = DNSPrivateZones("privatelink.blob.core.windows.net")
                dns_kv = DNSPrivateZones("privatelink.vaultcore.azure.net")

            with Cluster("Data services - public network access disabled (ES-25)"):
                sql_server = SQLServer("sql-nw-orderdesk-prd-frc\nEntra-only authentication")
                sql_db = SQLDatabase("NorthwindOrders\nGeneral Purpose, zone-redundant\nPITR 35 d, LTR 7 y")
                st_data = BlobStorage("stnworderdeskprdfrc\ncontainers: invoices, exchange")
                st_host = StorageAccounts("stnwfnhostprdfrc\nfunction host storage")
                vault = KeyVaults("kv-nw-orderdesk-prd-frc\nRBAC, purge protection")

            with Cluster("Managed identities (no passwords, NFR-05)"):
                id_web = ManagedIdentities("id-nw-orderdesk-web-prd-frc")
                id_xchg = ManagedIdentities("id-nw-orderdesk-xchg-prd-frc")
                id_deploy = ManagedIdentities("id-nw-orderdesk-deploy-prd-frc\nOIDC federated credential")

            with Cluster("Monitoring - one workspace (ES-26)"):
                workspace = LogAnalyticsWorkspaces("log-nw-orderdesk-prd-frc\nPerGB2018, 30 days, daily cap")
                insights = ApplicationInsights("appi-nw-orderdesk-prd-frc\nworkspace-based")
                alerts = Alerts("ag-nw-orderdesk-prd-frc\nalert rules + business-hours\nprocessing rule")

    # Browser traffic and sign-in.
    staff >> Edge(label="HTTPS 443, TLS 1.2+", color=NET) >> web
    web >> Edge(label="OpenID Connect sign-in", color=NET) >> entra
    plan >> Edge(label="hosts", color=OPS, style="dotted") >> web
    plan >> Edge(label="hosts", color=OPS, style="dotted") >> func

    # Private name resolution and private endpoints.
    vnet >> Edge(label="link", color=OPS, style="dotted") >> dns_sql
    vnet >> Edge(label="link", color=OPS, style="dotted") >> dns_blob
    vnet >> Edge(label="link", color=OPS, style="dotted") >> dns_kv
    dns_sql >> Edge(label="A record", color=OPS, style="dotted") >> pe_sql
    dns_blob >> Edge(label="A records", color=OPS, style="dotted") >> pe_blob
    dns_kv >> Edge(label="A record", color=OPS, style="dotted") >> pe_kv

    web >> Edge(label="1433 via private IP", color=DATA) >> pe_sql
    func >> Edge(label="1433 via private IP", color=DATA) >> pe_sql
    web >> Edge(label="443 invoices (read)", color=DATA) >> pe_blob
    func >> Edge(label="443 exchange files", color=DATA) >> pe_blob
    func >> Edge(label="443 host storage", color=DATA) >> pe_host
    func >> Edge(label="443 SFTP key reference", color=DATA) >> pe_kv
    web >> Edge(label="443 secret references", color=DATA) >> pe_kv

    pe_sql >> Edge(label="private link", color=DATA) >> sql_server
    sql_server >> Edge(color=DATA) >> sql_db
    pe_blob >> Edge(label="private link", color=DATA) >> st_data
    pe_host >> Edge(label="private link", color=DATA) >> st_host
    pe_kv >> Edge(label="private link", color=DATA) >> vault

    # Identities and roles.
    web >> Edge(label="uses", color=IDENT, style="dashed") >> id_web
    func >> Edge(label="uses", color=IDENT, style="dashed") >> id_xchg
    id_web >> Edge(label="SQL: read/write, no db_owner\nBlob Data Reader (invoices)\nKey Vault Secrets User", color=IDENT) >> sql_db
    id_xchg >> Edge(label="SQL: exchange role\nBlob Data Contributor (exchange)\nBlob Data Owner (host)\nKey Vault Secrets User", color=IDENT) >> st_data
    id_deploy >> Edge(label="Contributor on the resource group\n(design only, US-AZ-025)", color=IDENT, style="dashed") >> vnet

    # VPN: Lyon (temporary) and Antwerp (dedicated).
    gw_ip >> Edge(color=NET) >> gateway
    gateway >> Edge(color=NET) >> cn_lyon
    gateway >> Edge(color=NET) >> cn_antwerp
    cn_lyon >> Edge(color=NET) >> lgw_lyon
    cn_antwerp >> Edge(color=NET) >> lgw_antwerp
    lgw_lyon >> Edge(label="IPsec tunnel 1\n(removed at exit, US-AZ-066)", color=ONE_OFF, style="bold") >> lyon_fw
    lgw_antwerp >> Edge(label="IPsec tunnel 2 (dedicated,\nnot via Lyon, US-AZ-009)", color=FILES, style="bold") >> antwerp_fw
    func >> Edge(label="SFTP 22 to the Antwerp server only", color=FILES) >> gateway
    antwerp_fw >> Edge(color=FILES) >> antwerp_sftp

    lyon_sql >> Edge(label="database copy", color=ONE_OFF, style="bold") >> lyon_hosts
    lyon_files >> Edge(label="invoice copy", color=ONE_OFF, style="bold") >> lyon_hosts
    lyon_hosts >> Edge(label="1433 / 443 to the private endpoint IPs", color=ONE_OFF, style="bold") >> lyon_fw

    # Monitoring.
    web >> Edge(label="telemetry", color=OPS) >> insights
    func >> Edge(label="telemetry", color=OPS) >> insights
    insights >> Edge(color=OPS) >> workspace
    # One label for the three dotted diagnostics edges (three identical labels cluttered the
    # workspace node text).
    sql_db >> Edge(label="diagnostic settings\n(every resource)", color=OPS, style="dotted") >> workspace
    vault >> Edge(color=OPS, style="dotted") >> workspace
    gateway >> Edge(color=OPS, style="dotted") >> workspace
    workspace >> Edge(color=OPS) >> alerts

# Graphviz links icons by absolute path; embed them so the SVG is self-contained.
embed_icons(OUTPUT.with_suffix(".svg"))
