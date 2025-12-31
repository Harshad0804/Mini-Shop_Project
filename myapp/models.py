from django.db import models
from django.utils import timezone

# Create your models here.
class User(models.Model):
    fname=models.CharField(max_length=100)
    lname=models.CharField(max_length=100)
    email=models.EmailField()
    mobile=models.PositiveIntegerField()
    address=models.TextField()
    password=models.CharField(max_length=100)
    profile_picture=models.ImageField(upload_to="profile_picture/")
    usertype=models.CharField(max_length=100,default="buyer")

    def __str__(self):
        return self.fname+" "+self.lname
    
class Product(models.Model):
    category=(
        ("Men","Men"),
        ("Women","Women"),
        ("Kids","Kids"),
        ("Accessories","Accessories"),
        ("Clothing","Clothing"),
    )
    seller=models.ForeignKey(User,on_delete=models.CASCADE)
    product_category=models.CharField(max_length=100,choices=category)
    product_name=models.CharField(max_length=100)
    product_price=models.PositiveBigIntegerField()
    product_desc=models.TextField()
    product_image=models.ImageField(upload_to="product_images/")

    def __str__(self):
        return self.seller.fname+" - "+self.product_name
    
class Blog(models.Model):
    seller=models.ForeignKey(User,on_delete=models.CASCADE)
    blog_title=models.CharField(max_length=200)
    blog_content=models.TextField()
    blog_image=models.ImageField(upload_to="blog_images/")
    created_at=models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.blog_title
    
class Wishlist(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    time=models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.user.fname+" - "+self.product.product_name
    
class Cart(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    time=models.DateTimeField(default=timezone.now)
    product_price=models.PositiveBigIntegerField()
    product_qty=models.PositiveBigIntegerField()
    total_price=models.PositiveBigIntegerField()
    payment_status=models.BooleanField(default=False)

    def __str__(self):
        return self.user.fname+" - "+self.product.product_name
    
class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    mobile = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"