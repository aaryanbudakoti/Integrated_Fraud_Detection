import argparse
from pathlib import Path
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets
from src.document.model import build_model, get_transform
from src.utils.config import load_config

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--batch-size", type=int, default=16)
    args = ap.parse_args()

    cfg = load_config()
    root = Path(cfg["_root"])
    data_dir = root / "data/processed/document"
    if not data_dir.exists():
        raise SystemExit("Run scripts/create_document_dataset.py first.")

    ds = datasets.ImageFolder(data_dir, transform=get_transform())
    if len(ds) < 4:
        raise SystemExit("Need at least 4 images to train.")
    n_val = max(1, int(len(ds)*0.2))
    n_train = len(ds)-n_val
    train_ds, val_ds = random_split(ds, [n_train,n_val], generator=torch.Generator().manual_seed(42))
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False, num_workers=0)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = build_model(2).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    criterion = nn.CrossEntropyLoss()

    for epoch in range(args.epochs):
        model.train()
        total = correct = 0
        for x,y in train_loader:
            x,y=x.to(device),y.to(device)
            optimizer.zero_grad()
            loss=criterion(model(x),y)
            loss.backward()
            optimizer.step()
            total += y.numel()
            correct += (model(x).argmax(1)==y).sum().item()
        model.eval()
        vtotal=vcorrect=0
        with torch.no_grad():
            for x,y in val_loader:
                x,y=x.to(device),y.to(device)
                pred=model(x).argmax(1)
                vtotal += y.numel()
                vcorrect += (pred==y).sum().item()
        print(f"epoch={epoch+1}/{args.epochs} train_acc={correct/max(total,1):.3f} val_acc={vcorrect/max(vtotal,1):.3f}")

    out = root / cfg["document"]["model_path"]
    out.parent.mkdir(exist_ok=True)
    torch.save({"state_dict":model.state_dict(), "classes":ds.classes}, out)
    print(f"Saved model to {out}")

if __name__ == "__main__":
    main()
