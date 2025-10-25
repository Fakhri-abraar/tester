from extensions import db
from datetime import datetime

class FileShare(db.Model):
    __tablename__ = 'file_shares'
    
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey('files.id'), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    shared_with_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    permission = db.Column(db.String(20), default='read', nullable=False)
    shared_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    accessed_at = db.Column(db.DateTime, nullable=True)
    
    # Unique constraint: can't share same file with same user twice
    __table_args__ = (
        db.UniqueConstraint('file_id', 'shared_with_user_id', name='unique_file_share'),
    )
    
    def __repr__(self):
        return f'<FileShare file={self.file_id} to_user={self.shared_with_user_id}>'