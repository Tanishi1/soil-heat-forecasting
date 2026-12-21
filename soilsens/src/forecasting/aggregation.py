"""Keep prediction ensembles distinct from mean individual-model performance."""
import numpy as np


def mean_prediction(predictions):
    if not predictions:
        raise ValueError('At least one prediction array required')
    shape=np.shape(predictions[0])
    if any(np.shape(p)!=shape for p in predictions):
        raise ValueError('Ensemble members must have identical coordinates and shapes')
    return np.mean(predictions,axis=0)


def cluster_bootstrap_mean(diff, clusters, n=2000, seed=42):
    """Resample whole clusters; preserve event-weighted means within draws."""
    diff=np.asarray(diff,dtype=float);clusters=np.asarray(clusters)
    if diff.ndim!=1 or clusters.shape!=diff.shape or not np.isfinite(diff).all():
        raise ValueError('Finite paired differences with matching cluster labels required')
    labels,inverse=np.unique(clusters,return_inverse=True)
    if len(labels)<2:return np.nan,np.nan
    totals=np.bincount(inverse,weights=diff);counts=np.bincount(inverse)
    draw=np.random.RandomState(seed).choice(len(labels),size=(n,len(labels)))
    means=totals[draw].sum(1)/counts[draw].sum(1)
    return tuple(float(v) for v in np.percentile(means,[2.5,97.5]))
