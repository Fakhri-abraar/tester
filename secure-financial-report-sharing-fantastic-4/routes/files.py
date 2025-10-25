"""
File management routes
Handles file upload, download, listing, and deletion
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, make_response
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
import io
import time
import uuid
from datetime import datetime

from extensions import db
from models.file import File
from models.report import FinancialReport
from encryption.aes_handler import AESHandler
from encryption.des_handler import DESHandler
from encryption.rc4_handler import RC4Handler
from utils.key_manager import generate_file_key, encrypt_file_key, decrypt_file_key
from utils.file_handler import (
    is_allowed_file, generate_unique_filename, get_file_size,
    validate_file_size, save_encrypted_file, read_encrypted_file,
    format_file_size, get_file_category, ensure_upload_directory
)
from utils.validators import validate_algorithm, validate_filename
from utils.logger import log_crypto_operation

files_bp = Blueprint('files', __name__, url_prefix='/files')

# Ensure upload directory exists
ensure_upload_directory()


@files_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Handle file upload with encryption"""
    if request.method == 'GET':
        return render_template('upload.html')
    
    # Validate file presence
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('files.upload'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('files.upload'))
    
    # Get algorithm choice
    algorithm = request.form.get('algorithm', 'AES').upper()
    
    # Validate algorithm
    is_valid_algo, algo_error = validate_algorithm(algorithm)
    if not is_valid_algo:
        flash(algo_error, 'error')
        return redirect(url_for('files.upload'))
    
    # Validate filename
    is_valid_name, sanitized_name, name_error = validate_filename(file.filename)
    if not is_valid_name:
        flash(name_error, 'error')
        return redirect(url_for('files.upload'))
    
    # Check if file type is allowed
    if not is_allowed_file(sanitized_name):
        flash('File type not allowed. Allowed types: xlsx (not xls), png, jpg, jpeg, gif, pdf, doc, docx, txt, csv', 'error')
        return redirect(url_for('files.upload'))
    
    # Validate file size
    is_valid_size, size_error = validate_file_size(file)
    if not is_valid_size:
        flash(size_error, 'error')
        return redirect(url_for('files.upload'))
    
    try:
        # Read file data
        file_data = file.read()
        file_size = len(file_data)
        
        # Generate unique filename
        unique_filename = generate_unique_filename(sanitized_name)
        
        # Generate file encryption key
        file_key = generate_file_key(algorithm)
        
        # Select encryption handler
        if algorithm == 'AES':
            handler = AESHandler(file_key)
        elif algorithm == 'DES':
            handler = DESHandler(file_key)
        elif algorithm == 'RC4':
            handler = RC4Handler(file_key)
        else:
            flash('Invalid algorithm', 'error')
            return redirect(url_for('files.upload'))
        
        # Encrypt the file
        start_time = time.time()
        ciphertext, iv, encryption_time = handler.encrypt(file_data)
        
        # Encrypt the file key with user's session key
        encrypted_file_key = encrypt_file_key(file_key, current_user.session_key)
        
        # Save encrypted file to disk
        file_path = save_encrypted_file(ciphertext, unique_filename)
        
        # Create database record
        file_record = File(
            file_uuid=str(uuid.uuid4()),
            owner_id=current_user.id,
            original_filename=sanitized_name,
            encrypted_filename=unique_filename,
            file_size=file_size,
            encrypted_size=len(ciphertext),
            file_type=get_file_category(sanitized_name),
            encryption_algorithm=algorithm,
            cipher_mode='CBC' if algorithm in ['AES', 'DES'] else None,
            encrypted_key=encrypted_file_key,
            iv=iv.hex() if iv else None,
            encryption_time=encryption_time,
            uploaded_at=datetime.utcnow(),
            upload_date=datetime.utcnow()
        )
        
        db.session.add(file_record)
        db.session.commit()
        
        # Log the operation
        log_crypto_operation(
            user_id=current_user.id,
            file_id=file_record.id,
            operation_type='encryption',
            algorithm=algorithm,
            file_size=file_size,
            execution_time=encryption_time,
            success=True
        )
        
        # Process Excel file if applicable
        if get_file_category(sanitized_name) == 'excel':
            try:
                process_excel_file(file_data, file_record.id, algorithm)
                flash(f'File uploaded and encrypted successfully with {algorithm}! Excel data has been processed.', 'success')
            except Exception as excel_error:
                flash(f'File uploaded with {algorithm}, but Excel processing failed: {str(excel_error)}', 'info')
        else:
            flash(f'File uploaded and encrypted successfully with {algorithm}!', 'success')
        
        return redirect(url_for('files.my_files'))
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error uploading file: {str(e)}', 'error')
        return redirect(url_for('files.upload'))


@files_bp.route('/my-files')
@login_required
def my_files():
    """Display user's uploaded files"""
    # Get all files uploaded by current user
    files = File.query.filter_by(owner_id=current_user.id).order_by(File.upload_date.desc()).all()
    
    # Format file sizes
    for file in files:
        file.formatted_size = format_file_size(file.file_size)
    
    return render_template('files.html', files=files)


@files_bp.route('/download/<int:file_id>')
@login_required
def download(file_id):
    """Download and decrypt file"""
    # Get file record
    file_record = File.query.get_or_404(file_id)
    
    # Check if user owns the file (later we'll add sharing check)
    if file_record.owner_id != current_user.id:
        flash('You do not have permission to access this file', 'error')
        return redirect(url_for('files.my_files'))
    
    try:
        # Read encrypted file from disk
        encrypted_data = read_encrypted_file(file_record.encrypted_filename)
        
        # Decrypt the file key
        file_key = decrypt_file_key(file_record.encrypted_key, current_user.session_key)
        
        # Get IV if exists
        iv = bytes.fromhex(file_record.iv) if file_record.iv else None
        
        # Select decryption handler
        algorithm = file_record.encryption_algorithm
        if algorithm == 'AES':
            handler = AESHandler(file_key)
        elif algorithm == 'DES':
            handler = DESHandler(file_key)
        elif algorithm == 'RC4':
            handler = RC4Handler(file_key)
        else:
            flash('Unknown encryption algorithm', 'error')
            return redirect(url_for('files.my_files'))
        
        # Decrypt the file
        start_time = time.time()
        if algorithm == 'RC4':
            decrypted_data, decryption_time = handler.decrypt(encrypted_data)
        else:
            decrypted_data, decryption_time = handler.decrypt(encrypted_data, iv)
        
        # Log the operation
        log_crypto_operation(
            user_id=current_user.id,
            file_id=file_record.id,
            operation_type='decryption',
            algorithm=algorithm,
            file_size=file_record.file_size,
            execution_time=decryption_time,
            success=True
        )
        
        # Create response with proper headers for download managers (like IDM)
        response = make_response(decrypted_data)
        response.headers['Content-Type'] = 'application/octet-stream'
        response.headers['Content-Disposition'] = f'attachment; filename="{file_record.original_filename}"'
        response.headers['Content-Length'] = str(len(decrypted_data))
        response.headers['Cache-Control'] = 'no-cache'
        
        return response
        
    except Exception as e:
        # Log failed operation
        log_crypto_operation(
            user_id=current_user.id,
            file_id=file_record.id,
            operation_type='decryption',
            algorithm=file_record.encryption_algorithm,
            file_size=file_record.file_size,
            execution_time=0,
            success=False,
            error_message=str(e)
        )
        flash(f'Error downloading file: {str(e)}', 'error')
        return redirect(url_for('files.my_files'))


@files_bp.route('/download-encrypted/<int:file_id>')
@login_required
def download_encrypted(file_id):
    """Download the encrypted file (raw ciphertext) for testing/verification"""
    # Get file record
    file_record = File.query.get_or_404(file_id)
    
    # Check if user owns the file
    if file_record.owner_id != current_user.id:
        flash('You do not have permission to access this file', 'error')
        return redirect(url_for('files.my_files'))
    
    try:
        # Read encrypted file from disk
        encrypted_data = read_encrypted_file(file_record.encrypted_filename)
        
        # Send encrypted file to user
        encrypted_filename = f"ENCRYPTED_{file_record.original_filename}"
        return send_file(
            io.BytesIO(encrypted_data),
            as_attachment=True,
            download_name=encrypted_filename,
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        flash(f'Error downloading encrypted file: {str(e)}', 'error')
        return redirect(url_for('files.my_files'))


@files_bp.route('/delete/<int:file_id>', methods=['POST'])
@login_required
def delete(file_id):
    """Delete a file"""
    file_record = File.query.get_or_404(file_id)
    
    # Check ownership
    if file_record.owner_id != current_user.id:
        flash('You do not have permission to delete this file', 'error')
        return redirect(url_for('files.my_files'))
    
    try:
        # Delete crypto logs first (foreign key constraint)
        from models.log import CryptoLog
        CryptoLog.query.filter_by(file_id=file_record.id).delete()
        
        # Delete financial report records if exists
        FinancialReport.query.filter_by(file_id=file_record.id).delete()
        
        # Delete file from disk
        from utils.file_handler import delete_file
        delete_file(file_record.encrypted_filename)
        
        # Delete file record from database
        db.session.delete(file_record)
        db.session.commit()
        
        flash('File deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting file: {str(e)}', 'error')
    
    return redirect(url_for('files.my_files'))


def process_excel_file(file_data, file_id, algorithm):
    """
    Process Excel file and extract financial data
    Only works with .xlsx files (modern Excel format)
    .xls files (old format) are not supported by openpyxl
    """
    try:
        import openpyxl
        from io import BytesIO
        
        # Try to load workbook from bytes
        # This will fail for .xls files as they're not zip files
        try:
            workbook = openpyxl.load_workbook(BytesIO(file_data))
        except Exception as load_error:
            # If it's an .xls file, inform user
            if "zip" in str(load_error).lower():
                raise Exception("Only .xlsx files are supported for data extraction. Old .xls format is not supported by openpyxl. File is still encrypted and stored.")
            raise load_error
        
        sheet = workbook.active
        
        # Example: Extract some cells (customize based on your template)
        # Assuming a financial report template with specific cells
        revenue = sheet['B2'].value if sheet['B2'].value else 0
        expenses = sheet['B3'].value if sheet['B3'].value else 0
        profit = sheet['B4'].value if sheet['B4'].value else 0
        
        # Generate encryption key for report data
        report_key = generate_file_key(algorithm)
        
        # Select handler
        if algorithm == 'AES':
            handler = AESHandler(report_key)
        elif algorithm == 'DES':
            handler = DESHandler(report_key)
        else:
            handler = RC4Handler(report_key)
        
        # Encrypt values
        def encrypt_value(value):
            data = str(value).encode('utf-8')
            ciphertext, iv, _ = handler.encrypt(data)
            return ciphertext.hex(), iv.hex() if iv else None
        
        revenue_enc, revenue_iv = encrypt_value(revenue)
        expenses_enc, expenses_iv = encrypt_value(expenses)
        profit_enc, profit_iv = encrypt_value(profit)
        
        # Encrypt the report key
        encrypted_report_key = encrypt_file_key(report_key, current_user.session_key)
        
        # Store in database
        report = FinancialReport(
            file_id=file_id,
            revenue=revenue_enc,
            revenue_iv=revenue_iv,
            expenses=expenses_enc,
            expenses_iv=expenses_iv,
            net_profit=profit_enc,
            net_profit_iv=profit_iv,
            encrypted_key=encrypted_report_key,
            report_date=datetime.utcnow()
        )
        
        db.session.add(report)
        db.session.commit()
        
    except ImportError:
        raise Exception("openpyxl not installed. Install with: pip install openpyxl")
    except Exception as e:
        raise Exception(f"Excel processing error: {str(e)}")
