# AZ-104 Cheatsheets · Microsoft Azure Administrator

![AZ-104](https://img.shields.io/badge/Microsoft-AZ--104-0078D4?logo=microsoftazure&logoColor=white)
![Aligned](https://img.shields.io/badge/Microsoft%20Learn-Aligned%20Study%20Guide-0b3d91)
![Languages](https://img.shields.io/badge/languages-EN%20%7C%20ES-success)
![PDFs](https://img.shields.io/badge/PDFs-38-informational)
![Anki](https://img.shields.io/badge/Anki%20Flashcards-492%20EN%20%7C%20492%20ES-blueviolet)
![License](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey)

> 🇬🇧 English below · 🇪🇸 [Versión en español](#-español)

High-density, **exam-ready administration cheatsheets** for the **AZ-104: Microsoft Azure Administrator** certification — available in **English** and **Spanish**, complete with **Anki flashcard decks**, a **searchable web study portal**, and **editable HTML/CSS sources**.

---

## 🇬🇧 English

### What's inside?

Each topic fits in **3 or 4 crisp A4 pages** engineered for practical Azure administration, CLI/PowerShell syntax verification, and last-minute review:
- **18 topic cheatsheets** (`00` through `16` + side-by-side `★ Commands: Azure CLI & PowerShell`) covering 100 % of the five official AZ-104 exam domains, including **Exam Strategy, Surgical Use of In-Exam Microsoft Learn, Instant CIDR Subnetting Math, and Cross-Table Admin Checklists**.
- **One Complete 57-page Study Compendium PDF** featuring a **Cover + Interactive Clickable Table of Contents** grouped by official exam domain, **2-level PDF Bookmarks/Outlines**, `[^ TOC]` quick return links, and running page numbers.
- **492 Native Anki Flashcards** ([AZ-104-Flashcards-EN.apkg](anki/AZ-104-Flashcards-EN.apkg) & [TSV](anki/AZ-104-Flashcards-EN.tsv)) auto-generated from every *"Signals → Answer"* row and *"Mistakes to Avoid"* trap.
- **Interactive Searchable Web App** ([docs/index.html](docs/index.html)) ready for GitHub Pages with instant `Ctrl+K` full-text search, `EN / ES` toggle, Dark Mode, and mobile-responsive tables.
- **Source-as-Code (`src/`, `styles/`, `scripts/`)** validated by GitHub Actions CI so community administrators can submit clean Pull Requests.

### Quick Downloads

- **📘 Complete PDF (57 pages, interactive TOC & bookmarks):** [en/AZ-104-cheatsheets-complete-EN.pdf](en/AZ-104-cheatsheets-complete-EN.pdf)
- **🗂 Anki Spaced-Repetition Deck (492 cards):** [anki/AZ-104-Flashcards-EN.apkg](anki/AZ-104-Flashcards-EN.apkg)

### Study Roadmap by Official AZ-104 Domain

| Exam Domain & Weight | Cheatsheets to Study |
|---|---|
| **00 · Exam Strategy & Admin Mechanics** | `00` (In-exam Microsoft Learn tactics, CIDR `/29`–`/23` math, RBAC vs Policy vs Locks vs Deny Assignments, Move/Access/Network checklists) |
| **Domain 1 · Manage Azure Identities and Governance (20–25 %)** | `01` (Entra ID users, groups, licensing, B2B, SSPR & Auth Methods), `02` (Azure RBAC, custom roles, ABAC & Deny Assignments), `03` (Subscriptions, MGs, Policy, Locks, Tags & Costs) |
| **Domain 2 · Implement and Manage Storage (15–20 %)** | `04` (Storage Accounts, redundancy & failover, encryption, firewall & AzCopy), `05` (Keys, SAS, Stored Access Policies & Entra Kerberos/AD DS for Files), `06` (Blob tiers, Lifecycle, Versioning + Soft Delete & File Sync) |
| **Domain 3 · Deploy and Manage Azure Compute Resources (20–25 %)** | `07` (ARM Templates, Bicep & Deployment Stacks), `08` (VMs, Disks, Trusted Launch, Encryption at Host & SLAs), `09` (VMSS Flexible, Autoscale, Extensions & Azure Update Manager), `10` (ACR, ACI & Container Apps), `11` (App Service Plans, Slots, TLS, Backups & VNet Integration) |
| **Domain 4 · Implement and Manage Virtual Networking (15–20 %)** | `12` (VNets, Subnets, Peering, Routing LPM & VPN Gateway), `13` (NSGs, ASGs, Bastion SKUs, Service Endpoints & Private Endpoints), `14` (Azure DNS, Private Zones/Resolver, Load Balancer & Application Gateway v2) |
| **Domain 5 · Monitor and Maintain Azure Resources + CLI/PS (10–15 %)** | `15` (Azure Monitor Metrics, Log Analytics/KQL,AMA/DCR, Alerts & Network Watcher), `16` (Recovery Services vs Backup Vault, VM Restore & Site Recovery), `★` (Side-by-side Azure CLI & PowerShell + Cloud Shell) |

### Full Topic Index

| # | Topic | 🇬🇧 PDF | 🇪🇸 PDF |
|---|-------|---------|---------|
| 00 | Exam strategy, in-exam Microsoft Learn, CIDR & admin mechanics | [EN](en/cheatsheet-00-exam-strategy-ms-learn-admin-mechanics.pdf) | [ES](es/cheatsheet-00-estrategia-examen-ms-learn-mecanica-admin.pdf) |
| 01 | Microsoft Entra ID: users, groups, licensing, guests and SSPR | [EN](en/cheatsheet-01-entra-id-users-groups-licensing-sspr.pdf) | [ES](es/cheatsheet-01-entra-id-usuarios-grupos-licencias-sspr.pdf) |
| 02 | RBAC: built-in roles, scopes, inheritance and interpreting assignments | [EN](en/cheatsheet-02-rbac-roles-scopes-assignments.pdf) | [ES](es/cheatsheet-02-rbac-roles-ambitos-asignaciones.pdf) |
| 03 | Governance: subscriptions, management groups, Policy, locks, tags, costs and Advisor | [EN](en/cheatsheet-03-governance-subscriptions-policy-locks-tags-costs.pdf) | [ES](es/cheatsheet-03-gobernanza-suscripciones-policy-locks-tags-costes.pdf) |
| 04 | Storage accounts: types, redundancy, encryption, object replication, firewall, Storage Explorer and AzCopy | [EN](en/cheatsheet-04-storage-accounts-redundancy-encryption-firewall-azcopy.pdf) | [ES](es/cheatsheet-04-storage-accounts-redundancia-cifrado-firewall-azcopy.pdf) |
| 05 | Storage access: keys, SAS, stored access policies and identity for Azure Files | [EN](en/cheatsheet-05-storage-access-keys-sas-files-identity.pdf) | [ES](es/cheatsheet-05-acceso-storage-claves-sas-identidad-files.pdf) |
| 06 | Blob and Files: tiers, lifecycle, versioning, soft delete, snapshots and Azure File Sync | [EN](en/cheatsheet-06-blob-files-tiers-lifecycle-versioning-file-sync.pdf) | [ES](es/cheatsheet-06-blob-files-tiers-lifecycle-versioning-file-sync.pdf) |
| 07 | ARM templates and Bicep: structure, deployment, export and conversion | [EN](en/cheatsheet-07-arm-templates-bicep.pdf) | [ES](es/cheatsheet-07-arm-templates-bicep.pdf) |
| 08 | Virtual machines: creation, sizes, disks, encryption, moving and availability | [EN](en/cheatsheet-08-virtual-machines-disks-encryption-availability.pdf) | [ES](es/cheatsheet-08-maquinas-virtuales-discos-cifrado-disponibilidad.pdf) |
| 09 | VM Scale Sets, autoscale, extensions and VM access | [EN](en/cheatsheet-09-vmss-extensions-vm-operations.pdf) | [ES](es/cheatsheet-09-vmss-extensiones-operaciones-vm.pdf) |
| 10 | Containers: Container Registry, Container Instances and Container Apps | [EN](en/cheatsheet-10-containers-acr-aci-container-apps.pdf) | [ES](es/cheatsheet-10-contenedores-acr-aci-container-apps.pdf) |
| 11 | App Service: plans, scaling, slots, domains, TLS, backup and networking | [EN](en/cheatsheet-11-app-service-plans-slots-domains-tls-backup-networking.pdf) | [ES](es/cheatsheet-11-app-service-planes-slots-dominios-tls-backup-redes.pdf) |
| 12 | Virtual networks: VNet, subnets, public IPs, peering, routing and troubleshooting | [EN](en/cheatsheet-12-virtual-networks-vnet-ip-peering-routing.pdf) | [ES](es/cheatsheet-12-redes-virtuales-vnet-ip-peering-rutas.pdf) |
| 13 | Network security: NSG and ASG, effective rules, Bastion, service endpoints and private endpoints | [EN](en/cheatsheet-13-network-security-nsg-asg-bastion-endpoints.pdf) | [ES](es/cheatsheet-13-seguridad-red-nsg-asg-bastion-endpoints.pdf) |
| 14 | DNS and load balancing: Azure DNS, private zones, Load Balancer and Application Gateway | [EN](en/cheatsheet-14-dns-load-balancer.pdf) | [ES](es/cheatsheet-14-dns-load-balancer.pdf) |
| 15 | Azure Monitor: metrics, logs and KQL, alerts, Insights and Network Watcher | [EN](en/cheatsheet-15-azure-monitor-metrics-logs-kql-alerts-network-watcher.pdf) | [ES](es/cheatsheet-15-azure-monitor-metricas-logs-kql-alertas-network-watcher.pdf) |
| 16 | Backup and recovery: vaults, policies, restore and Site Recovery | [EN](en/cheatsheet-16-backup-site-recovery.pdf) | [ES](es/cheatsheet-16-backup-site-recovery.pdf) |
| ★ | Commands: equivalent Azure CLI and PowerShell, Cloud Shell and exam tricks | [EN](en/cheatsheet-commands-cli-powershell.pdf) | [ES](es/cheatsheet-comandos-cli-powershell.pdf) |

---

## 🇪🇸 Español

### ¿Qué vas a encontrar?

Apuntes de administración en formato **cheatsheet** de alta densidad para preparar la certificación **AZ-104: Microsoft Azure Administrator**. Cada tema cabe en **3 o 4 páginas A4**, va directo al grano y está diseñado tanto para resolver dudas operativas y de sintaxis CLI/PowerShell como para repasar justo antes del examen:

- **18 cheatsheets temáticas** (`00` a `16` + `★ Comandos equivalentes Azure CLI y PowerShell`) alineadas al 100 % con los 5 dominios oficiales de Microsoft Learn, incluyendo la nueva **`Cheatsheet 00` de Estrategia de Examen (uso quirúrgico de Microsoft Learn dentro del examen), Cálculo Rápido CIDR, Matriz RBAC/Policy/Locks/Deny Assignments y Checklists de Tablas Cruzadas**.
- **Un PDF completo de 57 páginas** con **Portada + Índice Interactivo Clicable por Dominio Oficial**, **marcadores laterales PDF (Bookmarks)** de 2 niveles, botón `[^ Índice]` en cada tema y numeración completa.
- **492 Flashcards nativas para Anki** ([AZ-104-Flashcards-ES.apkg](anki/AZ-104-Flashcards-ES.apkg) y [TSV](anki/AZ-104-Flashcards-ES.tsv)) generadas automáticamente a partir de todas las tablas *"Señales → Respuesta"* y *"Errores a evitar"*.
- **Portal Web Buscable** ([docs/index.html](docs/index.html)) listo para GitHub Pages con búsqueda instantánea (`Ctrl+K`), selector `EN / ES`, modo oscuro y tablas adaptadas a móvil.
- **Fuentes editables (`src/`, `styles/`, `scripts/`)** validadas con GitHub Actions CI para que cualquier administrador de la comunidad pueda proponer mejoras mediante *Pull Requests*.

> 💡 **¿Por qué las señales entre comillas (`"Señales → respuesta"`) están en inglés en la versión en español?**
> Es una decisión pedagógica deliberada: gran parte de los candidatos hispanohablantes realizan el examen AZ-104 en inglés para evitar ambigüedades de traducción de Pearson VUE, y quienes se examinan en español siguen necesitando identificar al instante los nombres exactos del portal, errores ARM y terminología de Microsoft Learn (*"minimize administrative effort"*, *"without downtime"*, *"grayed out"*). Todas las explicaciones, reglas y respuestas están íntegramente en castellano.

### Descargas rápidas

- **📘 Todo en un PDF (57 págs., con índice clicable y marcadores):** [es/AZ-104-cheatsheets-completo.pdf](es/AZ-104-cheatsheets-completo.pdf)
- **🗂 Mazo Anki de repetición espaciada (492 tarjetas):** [anki/AZ-104-Flashcards-ES.apkg](anki/AZ-104-Flashcards-ES.apkg)

### Ruta de estudio por Dominio Oficial AZ-104

| Dominio Oficial y Peso | Cheatsheets del bloque |
|---|---|
| **00 · Estrategia y Mecánica Admin** | `00` (Cómo usar Microsoft Learn en el examen, subredes CIDR `/29`–`/23`, RBAC vs Policy vs Locks vs Deny Assignments, algoritmos Move/Acceso/Red) |
| **Dominio 1 · Identidades y Gobernanza (20–25 %)** | `01` (Entra ID, grupos, licencias, B2B, SSPR y métodos de autenticación), `02` (RBAC, custom roles, ABAC y Deny Assignments), `03` (Suscripciones, MGs, Policy, Locks, Tags y Costes) |
| **Dominio 2 · Almacenamiento (15–20 %)** | `04` (Storage Accounts, redundancia y failover, cifrado, firewall y AzCopy), `05` (Claves, SAS, Stored Access Policies y Entra Kerberos/AD DS en Files), `06` (Tiers de Blob, Lifecycle, Versioning + Soft Delete y File Sync) |
| **Dominio 3 · Recursos de Cómputo, Contenedores e IaC (20–25 %)** | `07` (ARM Templates, Bicep y Deployment Stacks), `08` (VMs, Discos, Trusted Launch, Encryption at Host y SLA), `09` (VMSS Flexible, Autoscale, Extensiones y Azure Update Manager), `10` (ACR, ACI y Container Apps), `11` (App Service, Slots, TLS, Backup y VNet Integration) |
| **Dominio 4 · Redes Virtuales (15–20 %)** | `12` (VNets, Subredes, Peering, Rutas LPM y VPN Gateway), `13` (NSG, ASG, Bastion SKUs, Service Endpoints y Private Endpoints), `14` (Azure DNS, Zonas Privadas/Resolver, Load Balancer y Application Gateway v2) |
| **Dominio 5 · Monitorización, Backup y CLI/PS (10–15 %)** | `15` (Azure Monitor, Log Analytics/KQL, AMA/DCR, Alertas y Network Watcher), `16` (Recovery Services vs Backup Vault, Restore de VMs y Site Recovery), `★` (Azure CLI y PowerShell equivalentes + Cloud Shell) |

---

## 🛠 Repository Layout & Building from Source

```text
.
├── en/        19 English PDFs (18 topic cheatsheets + 57-page complete edition)
├── es/        19 Spanish PDFs (18 topic cheatsheets + 57-page complete edition)
├── anki/      Native Anki decks (.apkg) and TSV imports (492 EN + 492 ES cards)
├── docs/      Self-contained bilingual searchable web app (GitHub Pages ready)
├── src/       Editable HTML sources (src/en/*.html & src/es/*.html)
├── styles/    Shared A4 print stylesheet (cheatsheet.css)
└── scripts/   Build & verification scripts (build.py, build_anki.py, build_web.py)
```

To validate `EN ↔ ES` structural parity and rebuild everything locally (requires Python 3.10+, `pymupdf`, and Google Chrome / Chromium):

```bash
python3 scripts/build.py --verify-only   # Validate HTML & EN/ES section/table parity
python3 scripts/build.py                 # Render all individual + complete PDFs
python3 scripts/build_anki.py            # Regenerate Anki (.apkg & .tsv) flashcard decks
python3 scripts/build_web.py             # Regenerate docs/index.html searchable web app
```

### Disclaimer / Aviso

This is **unofficial** community study material, not affiliated with or endorsed by Microsoft. Azure services, SKUs, and defaults evolve continuously — always verify production configurations against [Microsoft Learn](https://learn.microsoft.com/azure/). Found an error or want to improve an explanation? Open an issue or submit a Pull Request editing `src/en/` and `src/es/`!

### License / Licencia

- 🇬🇧 **[CC BY-NC 4.0](LICENSE)** — You are free to copy, redistribute, and adapt this material for any **non-commercial** purpose, as long as you give credit. Commercial use is not permitted.
- 🇪🇸 **[CC BY-NC 4.0](LICENSE)** — Puedes copiar, redistribuir y adaptar libremente este material para cualquier uso **no comercial**, siempre que cites la fuente. No está permitido su uso con fines comerciales.
