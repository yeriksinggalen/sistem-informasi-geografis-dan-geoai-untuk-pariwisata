from pathlib import Path
import json,csv
import numpy as np
from scipy.ndimage import distance_transform_edt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix,classification_report,accuracy_score,balanced_accuracy_score,cohen_kappa_score
import sklearn,joblib
r=Path(__file__).resolve().parent;out=r/'hasil';a=np.load(out/'features.npz');X=a['X'];y=a['labels'];valid=a['valid'];spectral=a['spectral_mask'];H,W=y.shape
row,col=np.indices(y.shape);br=row//100;bc=col//100
holdout=(3*bc+2*br)%5==0  # 2-km blocks; deterministic split independent of labels
# Extend test-block exclusion by 200m for training samples; no use of holdout labels in model fitting.
far=distance_transform_edt(~holdout,sampling=20)>200
train=valid&(~holdout)&far;test=valid&holdout
rng=np.random.default_rng(58);sample=[];counts={}
for cls in range(1,6):
 idx=np.flatnonzero(train&(y==cls));test_n=int((test&(y==cls)).sum());assert len(idx)>0 and test_n>0,(cls,len(idx),test_n)
 n=min(len(idx),6000);chosen=rng.choice(idx,n,replace=False);sample.extend(chosen.tolist());counts[cls]=dict(train_candidates=len(idx),train_samples=n,test_pixels=test_n)
flat=X.reshape(-1,X.shape[-1]);yy=y.ravel();sample=np.array(sample); model=RandomForestClassifier(n_estimators=150,min_samples_leaf=5,max_features='sqrt',class_weight='balanced_subsample',random_state=58,n_jobs=4)
model.fit(flat[sample],yy[sample]);pred=np.zeros((H,W),dtype='uint8');pred[spectral]=model.predict(X[spectral]);testpred=pred[test]
cm=confusion_matrix(y[test],testpred,labels=np.arange(1,6));report=classification_report(y[test],testpred,labels=np.arange(1,6),output_dict=True,zero_division=0)
split=np.zeros((H,W),dtype='uint8');split[valid&~holdout&~far]=3;split[train]=1;split[test]=2
# test error only; never imply predictions in training as validation.
error=np.zeros((H,W),dtype='uint8');error[test&(pred==y)]=1;error[test&(pred!=y)]=2
np.savez_compressed(out/'predictions.npz',pred=pred,split=split,testerror=error,sampled=sample)
joblib.dump(model,out/'Model-RF.joblib',compress=3)
res=dict(random_seed=58,sklearn=sklearn.__version__,classes={1:'Pohon',2:'Semak/rumput',3:'Tanaman budidaya',4:'Terbangun',5:'Lahan terbuka'},n_train=int(len(sample)),n_test=int(test.sum()),n_blocks_total=len(set(zip(br.ravel(),bc.ravel()))),n_test_blocks=len(set(zip(br[test],bc[test]))),min_train_distance_m=float(distance_transform_edt(~holdout,sampling=20)[train].min()),counts=counts,accuracy=float(accuracy_score(y[test],testpred)),balanced_accuracy=float(balanced_accuracy_score(y[test],testpred)),macro_f1=float(report['macro avg']['f1-score']),kappa=float(cohen_kappa_score(y[test],testpred)),cm=cm.tolist(),classification=report,feature_importance=model.feature_importances_.tolist())
(out/'Agreement.json').write_text(json.dumps(res,indent=2))
with open(out/'Confusion-matrix.csv','w') as f:
 w=csv.writer(f);w.writerow(['Referensi / Prediksi',*res['classes'].values()]);w.writerows([[res['classes'][i+1],*row] for i,row in enumerate(cm)])
with open(out/'Per-class.csv','w') as f:
 w=csv.writer(f);w.writerow(['kelas','precision','recall','f1','holdout_support','train_n'])
 for i,n in res['classes'].items():z=report[str(i)];w.writerow([n,z['precision'],z['recall'],z['f1-score'],z['support'],counts[i]['train_samples']])
print(json.dumps(res,indent=2))
