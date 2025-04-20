import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

excel_data = """
Category,File,Mode,Full Valid,Partial Valid,Invalid,Tokens,Exec. Time (s),Overall Verdict
loop-new,count_by_1.c,BASE,Yes,None,None,306,1.6062,Fully Verified
loop-new,count_by_1.c,BASE + AST,Yes,None,None,390,1.3892,Fully Verified
loop-new,count_by_1_variant.c,BASE,Yes,None,None,307,1.2493,Fully Verified
loop-new,count_by_1_variant.c,BASE + AST,Yes,None,None,402,1.2342,Fully Verified
loop-new,count_by_2.c,BASE,Yes,None,None,320,1.5318,Fully Verified
loop-new,count_by_2.c,BASE + AST,Yes,None,None,410,1.7435,Fully Verified
loop-new,count_by_k.c,BASE,No,None,None,348,1.4045,Verification Failed
loop-new,count_by_k.c,BASE + AST,No,Yes,Yes,442,1.4249,Partially Verified
loop-new,count_by_nondet.c,BASE,No,Yes,Yes,356,1.6817,Partially Verified
loop-new,count_by_nondet.c,BASE + AST,No,Yes,Yes,562,1.6452,Partially Verified
loop-new,gauss_sum.c,BASE,No,None,Yes,362,1.7667,Verification Failed
loop-new,gauss_sum.c,BASE + AST,None,Yes,None,474,1.6721,Partially Verified
loop-new,half.c,BASE,No,Yes,None,386,2.0064,Partially Verified
loop-new,half.c,BASE + AST,No,Yes,Yes,554,1.6616,Partially Verified
loop-invariants,bin-suffix-5.c,BASE,Yes,None,None,318,1.8741,Fully Verified
loop-invariants,bin-suffix-5.c,BASE + AST,Yes,None,None,379,1.6239,Fully Verified
loop-invariants,const.c,BASE,Yes,None,None,324,1.3994,Fully Verified
loop-invariants,const.c,BASE + AST,Yes,None,None,439,1.4156,Fully Verified
loop-invariants,eq1.c,BASE,No,None,Yes,374,1.8569,Verification Failed
loop-invariants,eq1.c,BASE + AST,No,None,Yes,473,1.3413,Verification Failed
loop-invariants,eq2.c,BASE,No,None,Yes,348,1.6866,Verification Failed
loop-invariants,eq2.c,BASE + AST,No,None,Yes,400,1.3479,Verification Failed
loop-invariants,even.c,BASE,Yes,None,None,309,1.7127,Fully Verified
loop-invariants,even.c,BASE + AST,Yes,None,None,370,1.3616,Fully Verified
loop-invariants,linear-inequality-inv-a.c,BASE,No,None,Yes,419,1.7263,Verification Failed
loop-invariants,linear-inequality-inv-a.c,BASE + AST,No,Yes,Yes,523,2.0974,Partial Verified
loop-invariants,mod4.c,BASE,Yes,None,None,309,1.4586,Fully Verified
loop-invariants,mod4.c,BASE + AST,Yes,None,None,370,1.5664,Fully Verified
loop-invariants,odd.c,BASE,Yes,None,None,308,2.0257,Fully Verified
loop-invariants,odd.c,BASE + AST,Yes,None,None,369,1.6057,Fully Verified
loop-invgen,MADWiFi-encode_ie_ok.c,BASE,No,Yes,None,527,2.1498,Partial Verified
loop-invgen,MADWiFi-encode_ie_ok.c,BASE + AST,No,Yes,None,688,1.9908,Partial Verified
loop-invgen,NetBSD_loop.c,BASE,No,Yes,None,475,1.8816,Partial Verified
loop-invgen,NetBSD_loop.c,BASE + AST,No,Yes,None,609,1.9986,Partial Verified
loop-invgen,sendmail-close-angle.c,BASE,No,Yes,None,499,2.0739,Partial Verified
loop-invgen,sendmail-close-angle.c,BASE + AST,No,Yes,None,647,1.8086,Partial Verified
loop-simple,nested_1.c,BASE,Yes,None,None,318,2.5684,Fully Verified
loop-simple,nested_1.c,BASE + AST,Yes,None,None,405,2.2785,Fully Verified
loops,count_up_down-1.c,BASE,None,Yes,Yes,321,1.9778,Partial Verified
loops,count_up_down-1.c,BASE + AST,None,Yes,Yes,399,1.8716,Partial Verified
loops,for_infinite_loop_1.c,BASE,Yes,Yes,No,349,1.6543,Fully Verified
loops,for_infinite_loop_1.c,BASE + AST,Yes,None,None,429,1.2563,Fully Verified
loops,for_infinite_loop_2.c,BASE,Yes,None,None,350,1.6523,Fully Verified
loops,for_infinite_loop_2.c,BASE + AST,Yes,None,None,436,1.4598,Fully Verified
loops,sum01-2.c,BASE,None,Yes,None,362,1.2213,Partial Verified
loops,sum01-2.c,BASE + AST,None,Yes,None,474,1.6411,Partial Verified
loops,sum03-2.c,BASE,None,None,Yes,345,1.2656,Verification Failed
loops,sum03-2.c,BASE + AST,None,Yes,Yes,444,1.6075,Partial Verified
loops,sum04-2.c,BASE,None,Yes,Yes,340,1.8168,Partial Verified
loops,sum04-2.c,BASE + AST,None,Yes,Yes,449,1.6337,Partial Verified
loops,terminator_02-2.c,BASE,None,Yes,Yes,420,1.5387,Partial Verified
loops,terminator_02-2.c,BASE + AST,None,Yes,Yes,588,1.5035,Partial Verified
loops,terminator_03-2.c,BASE,None,Yes,Yes,372,1.6649,Partial Verified
loops,terminator_03-2.c,BASE + AST,None,Yes,Yes,444,1.5191,Partial Verified
loops,trex03-2.c,BASE,None,Yes,None,441,1.742,Partial Verified
loops,trex03-2.c,BASE + AST,None,Yes,None,711,1.4763,Partial Verified
loops,while_infinite_loop_1.c,BASE,Yes,None,Yes,304,1.8172,Fully Verified
loops,while_infinite_loop_1.c,BASE + AST,Yes,None,None,377,1.6457,Fully Verified
loops,while_infinite_loop_2.c,BASE,Yes,None,None,298,1.1956,Fully Verified
loops,while_infinite_loop_2.c,BASE + AST,Yes,None,None,347,1.2626,Fully Verified
loop-industry-pattern,mod3.c,BASE,None,Yes,Yes,431,1.5582,Partial Verified
loop-industry-pattern,mod3.c,BASE + AST,None,Yes,Yes,769,1.8933,Partial Verified
loop-crafted,simple_vardep_1.c,BASE,None,None,Yes,340,1.8405,Verification Failed
loop-crafted,simple_vardep_1.c,BASE + AST,None,None,Yes,500,1.9622,Verification Failed
loop-crafted,simple_vardep_2.c,BASE,None,None,Yes,356,1.3537,Verification Failed
loop-crafted,simple_vardep_2.c,BASE + AST,None,Yes,None,530,1.5615,Partial Verified
"""

from io import StringIO

df = pd.read_csv(StringIO(excel_data))

plt.figure(figsize=(14, 8))
sns.boxplot(x='Category', y='Exec. Time (s)', hue='Mode', data=df)
plt.title('Distribution of Execution Time by Category and Mode')
plt.xlabel('Category')
plt.ylabel('Execution Time (s)')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
# plt.show()

plt.figure(figsize=(14, 8))
sns.pointplot(x='Category', y='Exec. Time (s)', hue='Mode', data=df, dodge=True, errorbar='ci')
plt.title('Point Plot of Average Execution Time by Category and Mode')
plt.xlabel('Category')
plt.ylabel('Average Execution Time (s)')
plt.xticks(rotation=45, ha='right')
plt.legend(title='Mode')
plt.tight_layout()
plt.show()