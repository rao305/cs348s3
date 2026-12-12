# Azure for Students deployment

## Activate the student subscription

Sign up at https://azure.microsoft.com/en-us/free/students/ using your Purdue student email and complete academic verification. Azure for Students offers eligible students $100 credit without a credit card. Confirm an active Azure for Students subscription in the portal before continuing. Keep its spending limit and check the remaining balance.

## Cost and grading window

Use enough remaining student credit to cover the VM, disk, public IP, and networking through **December 23, 2026 at 11:59 p.m. course time**. The handout's grading window begins December 11 at 11:59 p.m. This deployment uses student credit. Its ability to stay within that credit depends on your balance, chosen resources, and subscription prices.

Sources checked December 10, 2026.

- [Azure for Students offer](https://azure.microsoft.com/en-us/pricing/offers/ms-azr-0170p/)
- [Linux VM quickstart](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/quick-create-cli)

One small Ubuntu VM hosts FastAPI, nginx, and PostgreSQL, placing both the database and app on Microsoft Azure. The public IP serves HTTP for this sample-data demo. PostgreSQL is local to the VM and the app authenticates using a Unix socket with peer authentication.

## Create the VM

In Azure Virtual Machines, create a VM in a dedicated resource group named soccer-scouting-stage3.

- Select the Azure for Students subscription.
- Choose an available region and Ubuntu Server 24.04 LTS, x64.
- Choose a small burstable VM such as Standard_B1s if your subscription offers it. Check its displayed price and quota. If unavailable, choose a permitted size whose total grading-window cost fits your credit.
- Use SSH public-key authentication with username azureuser. Save the private key locally.
- Use a Standard SSD LRS OS disk. Leave optional paid backup and monitoring services disabled.
- Permit SSH port 22 from your IP and HTTP port 80 publicly. Keep PostgreSQL port 5432 closed to the internet.
- Use a Standard static public IP. Include its cost and disk cost in your review.
- After reviewing the price, create the VM. Leave auto-shutdown disabled for grading.

Azure CLI can also create the same VM after sign-in. Region, size availability, and quota depend on your subscription.

## Upload and install

On your Mac, from the project directory, run the following.

~~~bash
bash deploy/package.sh
~~~

Substitute your private-key path and VM public IP.

~~~bash
chmod 600 /path/to/your-key.pem
scp -i /path/to/your-key.pem /tmp/soccer-scouting-stage3.tar.gz azureuser@YOUR_VM_IP:~/
ssh -i /path/to/your-key.pem azureuser@YOUR_VM_IP
~~~

Inside the VM, run the following.

~~~bash
mkdir -p ~/soccer-scouting-hub
tar -xzf ~/soccer-scouting-stage3.tar.gz -C ~/soccer-scouting-hub
cd ~/soccer-scouting-hub
sudo bash deploy/install.sh
~~~

The installer creates an app-specific OS user and PostgreSQL role, installs dependencies, initializes the database if needed, and enables a restarting systemd service behind nginx. Re-running it preserves initialized data. It targets a fresh dedicated Ubuntu VM.

Open http://YOUR_VM_IP/ from your Mac. Add a player, edit it, verify its filtered report changes, then delete it. Reload to confirm persistence. Reboot once before submitting and check the URL again.

## Record the cloud evidence

Show the Azure VM overview, public application URL, and these commands on the VM.

~~~bash
sudo systemctl status soccer-scouting postgresql nginx --no-pager
sudo -u postgres psql -d soccer_scouting_hub -c "SELECT current_database(), version();"
sudo journalctl -u soccer-scouting -n 30 --no-pager
curl -f http://127.0.0.1/api/positions
~~~

Include a live CRUD and report cycle. Leave the resources running through the grading window.

## Source and submission

The packaging script creates static/source-code.zip using an explicit list of source files. It includes the backend, frontend, SQL, demo notes, and verification and deployment scripts. Submit http://YOUR_VM_IP/static/source-code.zip as the application-code URL alongside the public app URL and the 5–10 minute recording. The handout gives GitHub as an example. This direct download supplies the project source without a separate account. A GitHub repository can also be provided if desired.

## After grading

After December 23 at 11:59 p.m. course time, delete the dedicated resource group, including the VM, disk, public IP, and network resources. Check deletion and final usage in the Azure portal.


## Deployed instance · December 10, 2026

- Application URL is http://52.159.73.64/
- Source download is http://52.159.73.64/static/source-code.zip
- Azure resource group is soccer-scouting-stage3.
- VM is soccer-scouting-vm in northcentralus, size Standard_B2ats_v2.
- Ubuntu 24.04 runs nginx, FastAPI, and PostgreSQL 16 on a persistent 30 GB Standard SSD.
- The subscription spending limit is on. Retail compute was $0.0094/hour at deployment. Disk, public IP, and traffic also consume student credit.
- Public HTTP is allowed. SSH is restricted to the deployment client's public IP. PostgreSQL is local to the VM.
- Public endpoint tests passed for CRUD, report changes, SQL-like input, concurrent-edit conflicts, and stale-delete protection.
- A reboot persistence check was performed before handoff.

Connect from this Mac with the generated private key.

~~~bash
ssh -i ~/.ssh/soccer-stage3 azureuser@52.159.73.64
~~~

If your home/network public IP changes, update the AllowSSH rule's source IP in the Azure network security group. The public HTTP application URL is independent of that SSH rule. Keep the private key local.

The Codex in-app browser blocked the direct IP URL during a preview attempt. HTTP endpoint checks from this Mac succeeded. Open the URL in your regular browser for the recording.

The source ZIP is generated from an explicit allowlist. It includes the project's code and coursework documentation. It excludes virtual environments, private keys, credentials, and caches.
