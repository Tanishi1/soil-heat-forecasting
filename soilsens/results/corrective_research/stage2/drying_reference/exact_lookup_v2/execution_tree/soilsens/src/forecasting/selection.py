"""Metadata for the threshold-accepted checkpoint, without changing selection."""
import math

MIN_DELTA = 1e-4


def accepted_checkpoint(history, min_delta=MIN_DELTA):
    """Replay the strict improvement rule used to save actual model tensors.

    A smaller logged loss need not replace a state: the improvement must exceed
    min_delta. Raw argmin is retained as a distinct diagnostic, never its label.
    """
    if not history or not math.isfinite(min_delta) or min_delta < 0:
        raise ValueError('Nonempty history and finite nonnegative min_delta required')
    best = math.inf
    selected = None
    previous = 0
    for row in history:
        epoch, loss = int(row['epoch']), float(row['val_loss'])
        if epoch <= previous or not math.isfinite(loss):
            raise ValueError('Epochs must increase and validation losses be finite')
        previous = epoch
        if loss < best - min_delta:
            best, selected = loss, epoch
    raw = min(history, key=lambda row: row['val_loss'])
    return dict(best_epoch=selected, best_state_epoch=selected, best_val_loss=best,
                raw_min_epoch=int(raw['epoch']), raw_min_val_loss=float(raw['val_loss']),
                selection_min_delta=float(min_delta),
                selection_rule='strict val_loss < accepted_best - min_delta')
