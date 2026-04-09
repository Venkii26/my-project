from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from institutions.models import Institution
from students.models import Student
from blockchain.contract import BlockchainService
from blockchain import config

class Command(BaseCommand):
    help = 'Sets up demo data: Superuser, Institution, Student'

    def handle(self, *args, **options):
        User = get_user_model()
        bs = BlockchainService()
        
        if not bs.is_connected():
            self.stdout.write(self.style.ERROR("Could not connect to Ganache. Ensure it is running at " + config.RPC_URL))
            return

        accounts = bs.w3.eth.accounts
        # Accounts[0] is deployer, let's use Accounts[1] for the institution
        if len(accounts) < 2:
            self.stdout.write(self.style.ERROR("Not enough Ganache accounts."))
            return
            
        inst_address = accounts[1]
        # In a real scenario, we'd need the private key. 
        # For Ganache, we often use the mnemonic or it's just a test environment.
        # I will ASK the user to update the private key in the admin panel or hardcode a placeholder
        # forcing the user to update it if they want to issue certs.
        # BUT for this demo to be "fully working", I should try to get a private key if possible,
        # or just use a dummy one and tell the user to fix it.
        # HOWEVER, if I use `w3.eth.accounts`, I don't get private keys.
        
        # PRO TIP: For Ganache default mnemonic "candy maple cake sugar pudding cream honey rich smooth crumble sweet treat"
        # The private key for account[1] (0xFFcf...) is 0x6cbed15c793ce57650b9877cf6fa156fbef513c4e6134f022a85b1ffddf9b551
        # I'll use a placeholder and print a warning.
        
        inst_private_key = "REPLACE_WITH_PRIVATE_KEY_FROM_GANACHE"
        
        # Create Superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin')
            self.stdout.write(self.style.SUCCESS("Superuser 'admin' created (password: admin)"))
        else:
            self.stdout.write("Superuser 'admin' already exists")

        # Create Institution
        inst, created = Institution.objects.get_or_create(
            wallet_address=inst_address,
            defaults={
                'name': 'Demo University',
                'private_key': inst_private_key
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Institution '{inst.name}' created with address {inst_address}"))
        else:
            self.stdout.write(f"Institution '{inst.name}' already exists")

        # Create Institution Admin User
        if not User.objects.filter(username='demo_admin').exists():
            user = User.objects.create_user('demo_admin', 'demo@example.com', 'password123')
            user.institution = inst
            user.save()
            self.stdout.write(self.style.SUCCESS("Institution admin 'demo_admin' created (password: password123)"))

        # Create Student
        student, created = Student.objects.get_or_create(
            email='student@example.com',
            defaults={
                'full_name': 'John Doe',
                'institution': inst
            }
        )
        if created:
             self.stdout.write(self.style.SUCCESS(f"Student '{student.full_name}' created"))

        self.stdout.write(self.style.WARNING(f"\nIMPORTANT: Please update the private key for {inst_address} in the Django Admin or Database to actually sign transactions!"))
        self.stdout.write(self.style.WARNING("For Ganache default mnemonic, Account 1 private key is often available in the Ganache UI."))
