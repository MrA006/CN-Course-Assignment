import torch

tensor = torch.rand(4, 5) 
print("Original tensor:\n", tensor)

reshaped = tensor.view(2, 10)
print("\nReshaped tensor:\n", reshaped)

mean = reshaped.mean()
std = reshaped.std()

print(f"\nMean: {mean.item():.4f}")
print(f"Standard Deviation: {std.item():.4f}")


