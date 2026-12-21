"""Accepted-state provenance survives interruption, including legacy metadata."""
from soilsens.scripts import verified_training as V
import torch


def test_best_epoch_survives_resume_without_replacing_tensor_state(tmp_path,monkeypatch):
    class Tiny(torch.nn.Module):
        def __init__(self):super().__init__();self.w=torch.nn.Parameter(torch.tensor(0.5))
        def forward(self,x):
            y=x[:,:,0]*self.w
            return y,y
    monkeypatch.setattr(V.T,'make_model',lambda *args:Tiny())
    values=iter([1.,.8,.79995,.79991]);states=[]
    def validate(model,*args):
        states.append(model.w.detach().clone());score=next(values)
        return score,score/2,score/2
    monkeypatch.setattr(V,'validation',validate)
    x=torch.ones(2,2,1);target=torch.zeros(2,2);mask=torch.ones(2,2)
    tensors=(x,target,target,mask,mask)
    config=dict(n_features=1,epochs=4,patience=8,batch=2)
    model,history=V.fit('V1',7,tensors,tensors,config,tmp_path,stop_after=2)
    assert model is None
    latest=torch.load(tmp_path/'latest.pt',weights_only=False)
    assert latest['best_state_epoch']==2
    # Older restart files did not contain the field: reconstruct it from the
    # immutable history and verify its best score, rather than relabel argmin.
    del latest['best_state_epoch'];V.atomic_torch(latest,tmp_path/'latest.pt')
    model,history=V.fit('V1',7,tensors,tensors,config,tmp_path)
    latest=torch.load(tmp_path/'latest.pt',weights_only=False)
    assert latest['best_state_epoch']==2 and latest['best']==.8
    assert torch.equal(model.w,states[1])
    assert torch.equal(model.w,latest['best_state']['w'])
    assert len(history)==4
