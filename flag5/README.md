# Dead Drop

## Problem Name

**Dead Drop --- C2 Beaconing and DNS Exfiltration**

## Challenge Category

Network Security / PCAP Analysis / C2 Detection / DNS Exfiltration

## Difficulty

**Medium to Hard**

## Description

A workstation may have been compromised and is communicating with an
external server at regular intervals. At first glance, the traffic
appears to be a mixture of ordinary DNS and HTTP activity.

Your task is to investigate the captured network traffic, identify the
suspicious communication, determine whether it represents
command-and-control (C2) activity, and recover the data that was
exfiltrated through DNS.

The challenge is designed so that finding the C2 server is not the end
of the investigation. The C2 traffic contains clues that lead to the
actual DNS exfiltration channel.

------------------------------------------------------------------------

# Questions

Solve the following questions in order:

1.  Which internal host appears to be the most suspicious?
2.  Which external destination is associated with that host?
3.  Does the communication with that destination show characteristics of
    C2 beaconing?
4.  What information is hidden inside the C2 traffic?
5.  Which DNS traffic is associated with the suspicious host?
6.  Which DNS queries contain the exfiltrated data?
7.  How should the DNS chunks be ordered?
8.  What encoding was used?
9.  What is the final flag?

------------------------------------------------------------------------

# Files

The main evidence file is:

``` text
challenge/dead_drop.pcap
```

You can investigate it using **Wireshark** or command-line tools such as
`tshark`.

------------------------------------------------------------------------

# Solution

## Step 1 --- Count the packets

Start by checking the total number of packets in the capture.

``` bash
tshark -r challenge/dead_drop.pcap | wc -l
```

Expected result:

``` text
477
```

### Why do we do this?

This gives us a basic understanding of the size of the capture and
confirms that the PCAP is readable.

In a real investigation, establishing basic facts about the evidence
before filtering it helps prevent incorrect assumptions.

------------------------------------------------------------------------

## Step 2 --- Identify the active hosts

Next, count packets by source IP:

``` bash
tshark -r challenge/dead_drop.pcap \
-T fields -e ip.src \
| sort | uniq -c | sort -nr
```

The important result is:

``` text
107  10.10.10.15
101  10.10.10.16
95   10.10.10.10
90   10.10.10.12
88   10.10.10.11
```

The host generating the most traffic is:

``` text
10.10.10.15
```

### Why do we do this?

A compromised machine often generates unusual or additional network
activity. Packet count alone does **not** prove that a host is
compromised, but it gives us a useful candidate for further
investigation.

------------------------------------------------------------------------

## Step 3 --- Find where the suspicious host communicates

Now investigate the destinations contacted by `10.10.10.15`:

``` bash
tshark -r challenge/dead_drop.pcap \
-Y "ip.src == 10.10.10.15" \
-T fields -e ip.dst \
| sort | uniq -c | sort -nr
```

The important destinations include:

``` text
70  10.10.10.53
10  185.199.108.50
10  10.10.10.22
10  10.10.10.20
7   10.10.10.21
```

The interesting destination is:

``` text
185.199.108.50
```

### Why is this suspicious?

The other destinations are internal addresses. `185.199.108.50` is an
external destination.

An internal workstation repeatedly communicating with an external server
deserves closer inspection, especially when the destination is not part
of the normal infrastructure.

------------------------------------------------------------------------

## Step 4 --- Investigate the timing

Check the traffic between the suspected host and the external server:

``` bash
tshark -r challenge/dead_drop.pcap \
-Y "ip.src == 10.10.10.15 && ip.dst == 185.199.108.50" \
-T fields \
-e frame.number \
-e frame.time_relative \
-e tcp.dstport
```

The traffic appears approximately at:

``` text
39.919   8080
45.575   8080
52.173   8080
58.147   8080
63.356   8080
70.349   8080
75.622   8080
81.043   8080
86.677   8080
91.931   8080
```

The intervals are roughly five to seven seconds apart.

### Why does this matter?

Regular periodic communication is a common characteristic of a C2
beacon.

The intervals are not perfectly identical, which makes the traffic look
more realistic. Small variations are commonly referred to as **jitter**.

At this point, we have a strong hypothesis:

``` text
10.10.10.15
      |
      | periodic HTTP traffic
      v
185.199.108.50:8080
```

------------------------------------------------------------------------

## Step 5 --- Inspect the C2 HTTP traffic

Filter the C2 traffic:

``` bash
tshark -r challenge/dead_drop.pcap \
-Y "tcp.port == 8080 && http.request" \
-T fields \
-e frame.number \
-e http.request.uri \
-e http.host \
-e http.file_data
```

The HTTP requests use:

``` text
POST /api/sync
Host: sync-update.example
```

The payloads are hexadecimal strings.

For example:

``` text
7374617475733d6f6b
```

can be converted from hexadecimal to text:

``` text
status=ok
```

You can decode the payloads with:

``` bash
echo '7374617475733d6f6b' | xxd -r -p
```

### Why do we inspect the payload?

Finding periodic traffic only tells us that the connection is
suspicious. The payload may contain commands, configuration values,
identifiers, or clues about what the compromised host is doing.

The C2 traffic reveals clues such as:

``` text
task=resolve
mode=hex
transform=reverse
route=resolver
```

There is also a fake flag:

``` text
FLAG{c2_found}
```

### Important

`FLAG{c2_found}` is a decoy. Finding the C2 channel is only part of the
challenge.

The clues indicate that the resolver/DNS traffic should be investigated
further.

------------------------------------------------------------------------

## Step 6 --- Investigate DNS traffic from the suspicious host

Filter DNS traffic generated by the suspected host:

``` bash
tshark -r challenge/dead_drop.pcap \
-Y "dns && ip.src == 10.10.10.15" \
-T fields \
-e frame.number \
-e dns.qry.name
```

Most queries look normal:

``` text
example.com
api.example.com
mail.example.com
status.example.com
```

However, some queries use the domain:

``` text
resolver-sync.example
```

For example:

``` text
blue.5754467b.resolver-sync.example
amber.7468655f.resolver-sync.example
red.7265736f.resolver-sync.example
```

### Why is this suspicious?

DNS normally resolves hostnames. Here, the subdomain contains strings
that look like hexadecimal data.

Long or unusual subdomain labels are a common sign of DNS tunneling or
DNS-based data exfiltration.

------------------------------------------------------------------------

## Step 7 --- Isolate the suspicious DNS channel

Use:

``` bash
tshark -r challenge/dead_drop.pcap \
-Y "dns.qry.name contains resolver-sync.example" \
-T fields \
-e frame.number \
-e dns.qry.name
```

The suspicious queries include both real exfiltration chunks and decoy
queries.

The real chunks use the labels revealed by the C2 `palette` clue:

``` text
blue
amber
red
green
purple
silver
orange
yellow
cyan
```

### Why do we need the C2 clue?

The PCAP intentionally contains decoy DNS queries. A solver should not
simply extract every query containing the suspicious domain.

The C2 traffic provides context that allows the investigator to
distinguish the relevant DNS records from unrelated traffic.

------------------------------------------------------------------------

## Step 8 --- Extract the real chunks

The real chunks are:

``` text
blue   → 5754467b
amber  → 7468655f
red    → 7265736f
green  → 6c766572
purple → 5f776173
silver → 5f746865
orange → 5f646561
yellow → 645f6472
cyan   → 6f707d
```

The packets are deliberately shuffled in the PCAP, so their capture
order is not the correct reconstruction order.

The C2 `palette` clue provides the intended order:

``` text
blue
amber
red
green
purple
silver
orange
yellow
cyan
```

------------------------------------------------------------------------

## Step 9 --- Reassemble the data

Concatenate the chunks in the palette order:

``` text
5754467b7468655f7265736f6c7665725f7761735f7468655f646561645f64726f707d
```

### Why do we reassemble them?

The data was split into multiple DNS labels so that no single DNS
request contains the complete flag.

The correct order is therefore necessary before decoding the data.

------------------------------------------------------------------------

## Step 10 --- Decode the hexadecimal data

Run:

``` bash
echo '5754467b7468655f7265736f6c7665725f7761735f7468655f646561645f64726f707d' | xxd -r -p
```

The result is:

``` text
WTF{the_resolver_was_the_dead_drop}
```

------------------------------------------------------------------------

# Final Answer

``` text
WTF{the_resolver_was_the_dead_drop}
```

------------------------------------------------------------------------

# Investigation Flow

The complete reasoning chain is:

``` text
PCAP
  |
  v
Identify active hosts
  |
  v
10.10.10.15
  |
  v
Find external communication
  |
  v
185.199.108.50:8080
  |
  v
Periodic HTTP requests
  |
  v
C2 beaconing
  |
  v
Inspect C2 payload
  |
  +--> Fake flag
  |
  +--> task=resolve
  +--> mode=hex
  +--> route=resolver
  |
  v
Investigate DNS
  |
  v
resolver-sync.example
  |
  v
Identify real chunks
  |
  v
Use palette/order clue
  |
  v
Reassemble chunks
  |
  v
Hex decode
  |
  v
WTF{the_resolver_was_the_dead_drop}
```

------------------------------------------------------------------------

# Wireshark Approach

The same investigation can be performed graphically in Wireshark.

Useful display filters include:

``` text
dns
```

``` text
ip.src == 10.10.10.15
```

``` text
tcp.port == 8080
```

``` text
ip.src == 10.10.10.15 && ip.dst == 185.199.108.50
```

``` text
dns.qry.name contains "resolver-sync.example"
```

A useful workflow is:

1.  Start with the complete packet list.
2.  Inspect protocol distribution.
3.  Identify unusual hosts and destinations.
4.  Follow the suspected C2 traffic.
5.  Inspect HTTP payloads.
6.  Extract the C2 clues.
7.  Return to DNS.
8.  Identify the suspicious subdomain pattern.
9.  Reassemble the chunks.
10. Decode the final data.

------------------------------------------------------------------------

# Challenge Design Notes

This challenge combines two techniques:

### 1. C2 Beaconing

The victim periodically contacts an external server.

The main indicator is the repeated connection to:

``` text
185.199.108.50:8080
```

with approximately five-to-seven-second intervals.

### 2. DNS Exfiltration

The stolen data is encoded as hexadecimal and split across DNS subdomain
labels.

The solver must correlate the C2 investigation with the DNS
investigation rather than treating them as two unrelated traffic
patterns.

------------------------------------------------------------------------

# Important Implementation Note

The current generated PCAP contains a `transform=reverse` C2 clue, but
the current exfiltration generator does not actually reverse the encoded
data before creating the DNS chunks.

Therefore, in the current PCAP, the practical reconstruction is:

``` text
palette order
    ↓
concatenate chunks
    ↓
hex decode
```

rather than:

``` text
palette order
    ↓
reverse
    ↓
hex decode
```

For a production version of the challenge, either:

-   remove the `transform=reverse` clue, or
-   actually reverse the data during generation and require the solver
    to reverse it before hexadecimal decoding.

This should be fixed before distributing the challenge so that every
clue corresponds to a real solving step.
