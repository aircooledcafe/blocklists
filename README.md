#### Blocklists and Tools
  
My blocklists and scripts for building them.  
  
**Get ASN Prefixes**  
The `prefixes.py` script, will grab all announced prefixes for a given asn.  
Can work with individual or lists of ASNs passed as arguments or files.  
  
```bash
usage: prefixes.py [-h] [-a ASN] [-l LIST] [-i INPUT_FILE] [-f]

Query RIPEstat and obtain a list of announced prefixes for a given ASN

options:
  -h, --help            show this help message and exit
  -a, --asn ASN         The ASN you want to query excluding AS, i.e. 1234
  -l, --list LIST       A comma separated list of ASNs to query, i.e. "1234,5678,8901"
  -i, --input-file INPUT_FILE
                        Path to a file containing ASNs to query
  -f, --file            Optional: Output ASNs to a file, will be a text named after the ASN
```
  
**Split and unifi CIDRs**  
The `split_unifi_cidrs.py` works through any lists of CIDR ranges and splits ipv4 and ipv6, de-duplicates, and merges all ranges in the given lists.  
  
```bash
Split mixed IPv4/IPv6 lists.

positional arguments:
  input_dir             Directory containing source list files

options:
  -h, --help            show this help message and exit
  -o, --output-dir OUTPUT_DIR
                        Output directory
  --glob GLOB           File glob pattern inside input_dir (default: *.txt)
  --recursive           Recurse into subdirectories
  --no-aggregate        Keep CIDRs without collapsing/merging
  --merge-all           Merge all inputs into merged_v4.txt and merged_v6.txt instead of per-file outputs
  --dry-run             Report counts without writing files
```
  
**Folders**  
`source_lists`  
Souirce lists of ASNs or IP addresses and CIDRs.  
  
`cidr_lists`  
RAW CIDR lists created from ASN lists.  

`merged_lists`  
De-duplicated and merged lists fro sue in firewalls.  
