import sys
sys.path.append('/app')
from app.database.connection import engine
from sqlalchemy import text

with engine.connect() as conn:
    # Update the role name from 'Admin' to 'ADMIN'
    result = conn.execute(text("UPDATE roles SET name = 'ADMIN' WHERE name = 'Admin'"))
    conn.commit()
    print(f'Updated {result.rowcount} role(s)')
    
    # Verify the change
    result = conn.execute(text('SELECT id, name FROM roles'))
    print('Roles after update:')
    for row in result:
        print(f'  ID: {row[0]}, Name: {row[1]}')
