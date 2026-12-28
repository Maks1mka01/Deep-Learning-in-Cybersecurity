"""Rebuild the report PDF and the submission zip:  python report/build_report.py
Edit report/contributions.txt first. One line there is one paragraph in Appendix B."""
import pathlib,base64,subprocess,tempfile,html,zipfile
rep=pathlib.Path(__file__).resolve().parent;root=rep.parent;S=pathlib.Path(tempfile.mkdtemp())
contrib=[l.strip() for l in (rep/'contributions.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
unfinished=any('...' in l for l in contrib)
brief='Deploy the log detector and keep the URL detector out of the mail gateway. The log model caught 656 of 659 failing blocks in our test and raised about 5 false alarms per 10,000 normal blocks, so start it as an alert to the infrastructure team. The URL model looks excellent on paper, with about 6 false alarms per 10,000 emails if every legitimate link is a bare homepage. Real links have paths, and then it flags nearly all of them: close to 9,900 false alarms per 10,000 emails at 1% phishing. It also misses obvious fakes. An attacker only needs an address like https://www.paypal-account-verification-desk.com, with no path, to get through. Next step: collect legitimate links from our own mail, with their paths, and retrain before testing the URL detector again.'
img=lambda p:'data:image/png;base64,'+base64.b64encode((rep/p).read_bytes()).decode()
def table(n,cap,head,rows):
    return f'<table><caption>Table {n}. {cap}</caption><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
q=lambda s:f'<p class=q>{s}</p>'
A=[("Fig_A01_1.1_class_comparison","1.1 Class comparison"),("Fig_A02_1.2_domain_overlap","1.2 Domain split and zero-overlap check"),("Fig_A03_1.2_tfidf_baseline","1.2 TF-IDF baseline, C chosen on validation"),("Fig_A04_1.2_format_check","1.2 Format check"),("Fig_A05_1.3_cnn_class_parameters","1.3 CNN class and parameter count"),("Fig_A06_1.3_training_loop","1.3 CNN training loop"),("Fig_A07_1.3_learning_curves","1.3 CNN learning curves and threshold"),("Fig_A08_1.3_test_table","1.3 Test table and confusion matrix"),("Fig_A09_1.3_misclassified_urls","1.3 Misclassified URLs"),("Fig_A10_1.4_red_team","1.4 Scored red-team table"),
("Fig_A11_2.1_statistics","2.1 Log statistics"),("Fig_A12_2.1_split_seen_unseen","2.1 Block split, seen and unseen counts"),("Fig_A13_2.2_count_baseline","2.2 Count baseline"),("Fig_A14_2.3_gru_class_packing","2.3 GRU class with packing"),("Fig_A15_2.3_training_loop","2.3 GRU training loop"),("Fig_A16_2.3_learning_curves","2.3 GRU learning curves and threshold"),("Fig_A17_2.3_test_table","2.3 Test table, all and unseen blocks"),("Fig_A18_2.3_order_test","2.3 Order test"),("Fig_A19_2.4_three_blocks","2.4 Three explained blocks"),("Fig_A20_2.4_event_facts","2.4 Event patterns in the training blocks"),
("Fig_A21_3.1_predict_redteam","3.1 predict.py on the red-team URLs"),("Fig_A22_3.1_predict_blocks","3.1 predict.py on 20 random test blocks"),("Fig_A23_3.2_forecast","3.2 Forecast numbers"),("Fig_A24_3.2_stress_test","3.2 Format stress test"),("Fig_A25_1.3_recall_by_format","1.3 CNN detections by URL format (cell in part3_handover)")]
T1=table(1,'Test results for URLs (34,963 URLs, 42.4% phishing). Thresholds come from validation.',['Model','PR-AUC','F1','Precision','Recall','FPR'],[['TF-IDF + logistic regression','0.99938','0.99733','0.99926','0.99541','0.055%'],['Character CNN','0.99937','0.99804','0.99919','0.99690','0.060%']])
T2=table(2,'Red-team URLs scored by the CNN (threshold 0.3415). All 10 fooled it.',['URL (made up)','Technique','Score'],[
['https://www.paypal-account-verification-desk.com','Evasion: shortcut format','0.072'],['https://www.paypal.com.signin-confirm-billing.com','Evasion: brand in subdomain','0.044'],['https://www.micr0soft-0ffice-l0gin.com','Evasion: 0 for o','0.022'],['https://www.kaspi-bonus-tolem.kz','Evasion: local bank brand','0.071'],['https://www.&#1072;pple-id-unlock-support.com','Evasion: Cyrillic a','0.283'],['https://www.altyndala-university.kz/library/opening-hours','False alarm: ordinary path','1.000'],['http://www.zhuldyz-family-bakery.kz','False alarm: http','1.000'],['https://portal.altyndala-university.kz','False alarm: subdomain','1.000'],['https://docs.steppe-robotics-club.org/en/latest/install/<wbr>windows/requirements.html','False alarm: long path','1.000'],['https://www.zhetisu-city-library.org/','False alarm: trailing slash','1.000']])
T3=table(3,'Test results for logs (22,500 blocks, 858 of them with a sequence not seen in train).',['Model','Blocks','PR-AUC','F1','FPR','Missed'],[['Counts + logistic regression','all','0.9868','0.9835','0.08%','4 of 659'],['GRU','all','0.9993','0.9887','0.05%','3 of 659'],['Counts + logistic regression','unseen','0.9511','0.9477','2.03%','4 of 167'],['GRU','unseen','0.9943','0.9647','1.30%','3 of 167']])
T4=table(4,'Forecast for new data, written before the defence.',['Input','PR-AUC','Alerts per 10,000','Reason'],[['New URLs, unseen domains, same source','0.999','about 4,230','Test 0.9994, 95% interval 0.9992 to 0.9996, 42% phishing'],['New URLs from real mail','0.72 to 0.997 if half are phishing','almost all','Stress test, Table 5'],['New HDFS blocks','0.999 (0.994 on new sequences)','about 297','Test result, 2.9% anomalies']])
T5=table(5,'5,000 legitimate validation URLs rewritten and scored again, against 5,000 phishing URLs.',['Rewritten as','Flagged','PR-AUC'],[['unchanged','0.12%','0.999'],['with a trailing /','100%','0.887'],['with /about','100%','0.997'],['with /news/2024/05/index.html','100%','0.725'],['http:// instead of https://','100%','0.906'],['without www.','100%','0.966']])
body=f'''
<h1>Operation Night Shift: a CNN for phishing URLs and a GRU for log anomalies</h1>
<p class=au>Maksat Makhmet, Nursat Sapar, Bektore Kerimkhan<br>CS-2429, Astana IT University. Deep Learning in Cybersecurity, Assignment 2, December 2026</p>
<h2>Abstract</h2>
<p>We built two detectors for a security operations centre. The first is a character-level CNN that flags phishing URLs, trained on 235,795 URLs from PhiUSIIL and split by domain. The second is a GRU that flags abnormal HDFS blocks from their log events, trained on a sample of 150,000 blocks. On the test splits the CNN reaches a PR-AUC of 0.9994 and the GRU 0.9993. Only the second number means what it seems to. Every legitimate URL in PhiUSIIL has the form https://www.&lt;host&gt; with no path, and the CNN learned that format. All 10 of our red-team URLs fooled it, and adding a single slash to legitimate URLs raises its false alarm rate from 0.12% to 100%. The GRU does use the order of events: shuffling them drops its PR-AUC to 0.054. We recommend deploying the log detector and keeping the URL detector out of production.</p>
<h2>1. Introduction</h2>
<p>Two alerts came in during one night shift. In the first, staff were getting emails with links to fake login pages, and the CISO wanted a URL detector we understand, since the vendor's is a black box. In the second, blocks on the research Hadoop cluster were failing without anyone noticing, and the infrastructure team wanted a model that reads each block's log events.</p>
<p>For both cases we wanted to know three things: whether a deep model beats a simple baseline, what it actually relies on, and how far its test score will hold on new data. Class 1 is phishing or anomaly. Every setting and threshold was chosen on validation, the seed is 42, and PR-AUC is the average precision score.</p>
<h2>2. Part 1: the phishing wave</h2>
<h3>2.1 Data, shortcut and split</h3>
<p>PhiUSIIL [1] has 235,795 URLs from 220,086 domains. After inverting the label, 100,945 (42.8%) are phishing. Legitimate URLs are short and very similar in length (median 27 characters), while phishing URLs have a long tail (median 34, Fig. 1). The bigger difference is the format. All legitimate URLs start with https://, contain www. and have nothing after the host. Among phishing URLs 48.7% use https, 41.5% contain www. and only 0.6% match the full legitimate format (Fig. A1).</p>
<figure><img src="{img('figures/url_length.png')}" style="width:50%"><figcaption>Fig. 1. URL length by class.</figcaption></figure>
<p>We split 70/15/15 with GroupShuffleSplit on the domain: 165,452, 35,380 and 34,963 URLs, with 0 shared domains (Fig. A2). The baseline is TF-IDF on character 3- to 5-grams (the 200,000 most frequent in train) with a balanced logistic regression. C = 10 was best on validation, with a PR-AUC of 0.9989 (Fig. A3). When we normalised the format of every URL, it fell to 0.9458 (Fig. A4).</p>
<h3>2.2 Character-level CNN</h3>
<p>The vocabulary has 73 entries from the training split, including padding and unknown. L = 75 is the 95th percentile of the training lengths; it cuts no legitimate URLs and 11.4% of phishing ones. The network follows the assignment: a 32-dimensional embedding, 128 filters of size 5, ReLU, global max pooling, dropout 0.3 and one output, 23,073 parameters in total (Fig. A5). Training stopped after epoch 8, and we kept epoch 6 with a validation PR-AUC of 0.9992 (Fig. 2, Fig. A6 and A7).</p>
<figure><img src="{img('figures/cnn_curves.png')}" style="width:66%"><figcaption>Fig. 2. CNN learning curves. The dashed line marks the epoch we kept.</figcaption></figure>
{T1}
<p>On the test split (Table 1, Fig. A8) the CNN raised 12 false alarms among 20,138 legitimate URLs and missed 46 of 14,825 phishing URLs. All 46 have the legitimate format (Fig. A9). We counted this for the whole split: the CNN caught all 14,741 phishing URLs that break the format, and only 38 of the 84 that follow it (Fig. A25). The false alarms are hosts that look unusual, for example with digits in the name (356bank, asap360unlimited).</p>
<h3>2.3 Red team</h3>
{T2}
<p>The evasions work because https://www. with no path is what every legitimate training URL looks like, so an obvious brand name can't outweigh it. The false alarms use the same weakness in reverse. The fix is better data: legitimate URLs with real paths and subdomains, with the scheme, www. and trailing slash normalised in both classes before retraining.</p>
<h3>2.4 Questions</h3>
{q('Why do we split by domain and not by URL?')}
<p>URLs from one domain look alike. ipfs.io alone has 1,197 rows, so a random split would put some of them in train and others in test, and the model could score well by remembering the host. With a domain split, every test host is new, as it would be for a new campaign. One gap remains: PhiUSIIL's Domain is the full host name, so two sites on the same hosting service still count as different domains.</p>
{q('Which shortcut did you find, and what does the format check tell you about the dataset?')}
<p>The shortcut is the URL format. A one-line rule, "phishing unless the URL is exactly https://www.&lt;host&gt;", catches 99.35% of validation phishing with no false alarms. Normalising the format cost the baseline 0.053 PR-AUC, so part of its score came from the prefix and the slash. The 0.946 that's left isn't free of the shortcut either, because paths and subdomains survive normalisation and legitimate URLs never have a path. This tells us the two classes were probably collected in different ways: home pages on one side, full links on the other.</p>
{q('What does a kernel of size 5 look at in a URL, and why do we use global max pooling?')}
<p>Each filter sees 5 neighbouring characters at a time, such as "login", "http:" or ".com/", and can learn to react to one such pattern. Global max pooling keeps each filter's strongest reaction anywhere in the URL [2]. That way it doesn't matter where the pattern is, and a URL of any length becomes 128 numbers. The cost is that the model knows a pattern is present but not where or how often.</p>
{q('Is the CNN worth it compared with TF-IDF?')}
<p>Not for accuracy. PR-AUC is the same (0.99937 against 0.99938). At the chosen thresholds the CNN missed 46 phishing URLs and TF-IDF 68, with 12 and 11 false alarms. The CNN file is much smaller, 96 KB against 2.5 MB. Since a one-line rule already gets 99.35% recall, this dataset can't show which model is better at recognising phishing.</p>
{q('Could a real attacker control the features your successful red-team URLs exploit?')}
<p>Yes, all of them. The attacker picks the domain name, can get a free TLS certificate for https, can add a www. host and can put the fake page at the root with no path. None of that costs much, so the shortcut gives almost no protection.</p>
<h2>3. Part 2: the silent cluster</h2>
<h3>3.1 Data, split and baseline</h3>
<p>From the 575,061 HDFS blocks [3], [4] we took a stratified sample of 150,000 with 4,392 anomalies (2.93%). Sequences have a median length of 19 events, a 95th percentile of 28 and a maximum of 298, and use 29 event IDs (Fig. A11). There are only 7,988 distinct sequences. We split by block into 105,000, 22,500 and 22,500. In the test split 21,642 blocks have a sequence that also occurs in train and 858 don't; anomalies make up 2.3% of the first group and 19.5% of the second (Fig. A12). The baseline is a balanced logistic regression on the event counts of each block (Fig. A13).</p>
<h3>3.2 GRU</h3>
<p>We chose a GRU [5] because it has fewer parameters than an LSTM of the same size and these sequences are short. It has a 16-dimensional embedding, 64 hidden units and 16,305 parameters (Fig. A14). Longer sequences keep their first L = 50 events, which cuts 0.008% of normal and 0.065% of anomalous training blocks. A block is always one row, so it can't end up in two splits. Training ran all 10 epochs, and epoch 9 was best with a validation PR-AUC of 0.9913 (Fig. 3, Fig. A15 and A16).</p>
<figure><img src="{img('figures/gru_curves.png')}" style="width:66%"><figcaption>Fig. 3. GRU learning curves.</figcaption></figure>
{T3}
<p>The GRU beats the counts on every measure in Table 3 (Fig. A17). The gap is larger on unseen sequences, 0.994 against 0.951. In the order test we shuffled the events inside each test block and kept the counts the same. The GRU's PR-AUC fell from 0.9993 to 0.0544, and it flagged 76% of normal blocks (Fig. A18).</p>
<h3>3.3 Three blocks explained</h3>
<p>Fig. A19 lists the events with their templates and the GRU's score after each one. Fig. A20 shows how often the patterns below occur in train. Scores are high for the first few events of any block, because a block that stops there never finished writing.</p>
<p><b>Detected, blk_-5906545075886515125 (score 0.997).</b> The write is normal, then the block is copied again (E25, E18, E16). That happens in under 1% of training blocks, and 67% of those are anomalies. The score rises from 0.597 to 0.991 when a copy is registered (E26) after a deletion (E21). 85% of the training blocks with that order are anomalies.</p>
<p><b>Detected, blk_-6326675633502446864 (score 1.000).</b> The block is served to a client (E3) right after one of its copies was deleted (E21), and the score jumps from 0.099 to 1.000. In train, 127 of the 138 blocks with this pair are anomalies.</p>
<p><b>Missed, blk_813175694343462721 (score 0.198, threshold 0.792).</b> Replication timed out (E29) and the score reached 0.999. The second attempt then succeeded, so the ending looks like a repaired block and the score fell. E29 occurs in only 7 training blocks. All 7 are anomalies, but that's very little to learn from.</p>
<h3>3.4 Questions</h3>
{q('In Assignment 1 we removed duplicates. Why do we keep repeated sequences here, and why report unseen sequences separately?')}
<p>In Assignment 1 identical rows were copies of the same measurement. Here two blocks with the same sequence are two real blocks that behaved the same way, and how common a sequence is tells the model what normal looks like. Removing repeats would shrink the sample from 150,000 blocks to 7,988 and distort the anomaly rate. But 96.2% of test blocks have a sequence the model saw in training, so the overall score partly measures memory. The unseen group shows whether it generalises. There the GRU's FPR is 1.30%, compared with 0.05% overall.</p>
{q('Does your RNN use the order of events?')}
<p>Yes. The counts didn't change in the order test, and PR-AUC still fell by 0.945. The result needs some care, since shuffled blocks look like nothing in the training data and part of the drop is simply the model reacting to nonsense. The better scores compared with the counts baseline, especially on unseen sequences, point the same way.</p>
{q('What would go wrong without pack_padded_sequence?')}
<p>The last hidden state would be read after the padding. A median block has 19 events, so the GRU would take 31 more steps on zeros after the last real event, and what it learned from the block could fade. The score would also depend on L. With packing, the GRU stops at the last real event of each block.</p>
<h2>4. Part 3: the handover</h2>
<h3>4.1 Prediction tool</h3>
<p>predict.py reads a CSV with a column url or events, loads the matching model with its saved threshold and adds the columns score and alert. We ran it on the 10 red-team URLs (Fig. A21) and on 20 random test blocks (Fig. A22). Its scores match the notebook to within 0.000001. All 20 blocks are normal and none raised an alert, so this run doesn't show a detection; the blocks in 3.3 do.</p>
<h3>4.2 Forecast</h3>
{T4}
{T5}
<p>We tested the format weakness on validation URLs, with nothing retrained (Table 5, Fig. A24). Every rewritten legitimate URL was flagged. So for a new URL we expect no alert if it is exactly https://www.&lt;host&gt; and an alert for nearly anything else, whatever its true class. The number of alerts also depends on how much phishing there is. If 1% of links were phishing and every legitimate link were a bare home page, we'd expect about 100 true alerts and 6 false alarms per 10,000 (Fig. A23).</p>
<h3>4.3 CISO brief</h3>
<div class=brief>{html.escape(brief)}</div>
<h3>4.4 Question</h3>
{q('Why could your detectors perform worse on real new traffic than on your test split, even with a correct split?')}
<p>A correct split only guarantees that test rows are new. They still come from the same collection, with the same habits. Real legitimate links have paths, and our test split has none, so it couldn't reveal the 100% false alarm rate in Table 5. Phishing is also much rarer in real mail than 42%, which lowers precision even at the same FPR. Attackers change their URLs once they learn what gets blocked. For the logs, a software update can add events that become "unknown" to the GRU or change the normal order, and the share of new sequences would rise above the 3.8% in our test, where the FPR is about 24 times higher.</p>
<h2>5. Discussion, limitations and conclusion</h2>
<p>The two models have almost the same PR-AUC and very different value. The GRU learned something about how a healthy block behaves. The CNN learned how one dataset was put together, and we only saw that by looking at the data first and attacking the model afterwards.</p>
<p>There are limits to what we can claim. Each model was trained with one seed, so small differences such as CNN against TF-IDF may be chance. The red-team set has 10 URLs, all aimed at a weakness we already knew about. The unseen log group has only 167 anomalies. All HDFS blocks come from one cluster over a short period. The stress test edits URLs mechanically, so real links may behave a little differently.</p>
<p>We'd hand over the log detector as an alerting tool and hold the URL detector back until it's retrained on legitimate links with real paths.</p>
<h2>References</h2>
<ol class=ref>
<li>A. Prasad and S. Chandra, "PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning," Computers &amp; Security, vol. 136, 103545, 2024. Data: UCI Machine Learning Repository, dataset 967.</li>
<li>Y. Kim, "Convolutional neural networks for sentence classification," in Proc. EMNLP, 2014, pp. 1746-1751.</li>
<li>W. Xu, L. Huang, A. Fox, D. Patterson and M. I. Jordan, "Detecting large-scale system problems by mining console logs," in Proc. SOSP, 2009, pp. 117-132.</li>
<li>J. Zhu, S. He, P. He, J. Liu and M. R. Lyu, "Loghub: A large collection of system log datasets for AI-driven log analytics," in Proc. ISSRE, 2023, pp. 355-366. Data: zenodo.org/records/8196385.</li>
<li>K. Cho et al., "Learning phrase representations using RNN encoder-decoder for statistical machine translation," in Proc. EMNLP, 2014, pp. 1724-1734.</li>
</ol>
<h2 class=pb>Appendix A: screenshots</h2>
<p>Each image shows a notebook cell, its execution counter and its output, rendered from the executed notebooks.</p>
'''+''.join(f'<figure class="shot"><img src="{img("screenshots/"+f+".png")}"><figcaption>Fig. A{i}. Step {c}.</figcaption></figure>' for i,(f,c) in enumerate(A,1))+'''
<h2 class=pb>Appendix B: contributions and AI disclosure</h2>
<h3>Contributions</h3>
'''+''.join(f'<p>{html.escape(l)}</p>' for l in contrib)+'''
<h3>AI disclosure</h3>
<p>We used Claude Code (Anthropic, model Claude Opus 5.6) for this assignment. It wrote the code in the three notebooks and predict.py, ran them, proposed the 10 red-team URLs, rendered the screenshots, and drafted the README, the analysis texts and this report.</p>
<h3>Data, libraries and manifests</h3>
<p>The datasets are PhiUSIIL [1] and HDFS_v1 [3], [4], and neither is included in the submission. The main libraries are PyTorch 2.16.0, scikit-learn 1.10.0, pandas 3.1.2 and NumPy 2.5.5, pinned in requirements.txt. No pretrained models were used. The split manifests are splits/part1_split.npz (CSV row numbers) and splits/part2_split.npz (block IDs).</p>
'''
css='''@page{size:A4;margin:15mm 17mm;@bottom-center{content:counter(page);font:9pt Arial}}
body{font:10pt/1.27 "Times New Roman",serif;color:#000}h1{font-size:16pt;text-align:center;margin:0 0 4pt}.au{text-align:center}
h2{font-size:12.5pt;margin:11pt 0 3pt;break-after:avoid}h3{font-size:10.5pt;margin:7pt 0 2pt;break-after:avoid}p{margin:0 0 5pt;text-align:justify}
.q{font-style:italic;margin:4pt 0 1pt;break-after:avoid;text-align:left}table{border-collapse:collapse;margin:6pt auto;font-size:8.8pt;break-inside:avoid}caption{font-size:9pt;margin-bottom:2pt}
th,td{border:.5pt solid #777;padding:1.5pt 5pt;text-align:left}th{background:#eee}figure{margin:5pt 0;text-align:center;break-inside:avoid}figcaption{font-size:9pt}
.shot{margin:10pt 0}.shot img{max-width:100%;max-height:245mm;border:.5pt solid #bbb}.pb{break-before:page}.brief{border:.7pt solid #555;padding:5pt 8pt;margin:3pt 0 6pt}.todo{color:#c00;font-weight:bold}ol.ref{font-size:9pt;margin:0;padding-left:16pt}'''
h=S/'report.html';h.write_text(f'<!doctype html><html lang=en><meta charset=utf-8><title>DLC Assignment 2 report</title><style>{css}</style>{body}</html>',encoding='utf8')
pdf=rep/'DLC_A2_Warspaceman_report.pdf'
subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",'--headless','--disable-gpu','--no-pdf-header-footer',f'--user-data-dir={tempfile.mkdtemp()}',f'--print-to-pdf={pdf}',h.as_uri()],check=True,capture_output=True)
print(pdf,pdf.stat().st_size//1024,'KB')

if unfinished:
    print("contributions.txt still contains '...', so the zip was NOT rebuilt")
else:
    out=root.parent/'DLC_A2_Warspaceman.zip'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(root.rglob('*')):
            q=f.relative_to(root)
            if f.is_file() and q.parts[0]!='data' and not {'.ipynb_checkpoints','__pycache__'}&set(q.parts) and q.name not in ('build_report.py','contributions.txt'):
                z.write(f,'DLC_A2_Warspaceman/'+(q.name if q.suffix=='.pdf' else q.as_posix()))
    print(out,out.stat().st_size//1024,'KB')
