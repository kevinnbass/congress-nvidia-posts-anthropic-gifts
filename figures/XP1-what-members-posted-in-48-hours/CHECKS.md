# Checks on the published tables and figure

No person checked this entry. The record check and image rebuild in [Reproduce](REPRODUCE.md) gave these results.

```text
PASS. 94 posts by 62 members. 331 gift entries. Employees 39, AnthroPAC 17, lobbyists 31, any 49.
Caption substring matches, ignoring case and including links. Anthropic 0. Nvidia 12.
Employee and union counts. Traced to own committees 38/49. Drop whole gifts only 31/48.
Also drop four routed notices 30/47. Also drop nine allocations 30/47.
Coverage, member and post IDs, gift records, categories, roster and alternatives agree.
record.tsv f1ea8a7225e6d7c02339d1bb8e2fb5983704b68ab680671c1e53fab95310ddb1
elements.tsv 678f21fe9602db6c53671115c1c3bf73b8c27777749f4f250307014a56be770d
figure.html 550ab660f03294603e3c9ab2eaaf0eb652d1465328c92bcbd6a19928b9bd3924
figure.png 15da291cf0f056a3c76442d9011642bf50e300de226c245f17d9bdac327ced0e
```

A case-insensitive search for Anthropic in the text of the 94 posts returned zero. The script counts captions that contain the name. Nvidia appeared in 12 captions including web addresses and 11 after removing addresses. The [subject table](record/subjects.tsv) also counts references to Jensen Huang in the Nvidia matter. The difference is the link in [John Cornyn’s post](https://x.com/JohnCornyn/status/2133883962133188742). These results concern the saved text, including any words the member typed as a quotation. They exclude the contents of linked pages, separately quoted posts, pictures and video.

The figure contains 102 elements. Its 97 record entries include the labels, members, totals and layout. The member IDs and all three category flags match the gift and post tables. Each of the eight groups counts a member once. The category totals overlap.

The comparison of [joint fundraising rules](record/joint/joint_treatments.tsv) varies the treatment of employee gifts only. The [separate Stanton test](record/sensitivity.tsv) changes the treatment of his filing only.
