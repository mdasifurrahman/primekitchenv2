from django.contrib.admin import AdminSite

class PrimeAdminSite(AdminSite):
    site_header = "Prime Kitchen Admin"
    site_title = "Prime Kitchen Admin"
    index_title = "Manage site content"
    enable_nav_sidebar = True

prime_admin_site = PrimeAdminSite(name="prime_admin")
