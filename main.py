import os
import uuid
from flask import (Blueprint, render_template, current_app, request,
                   redirect, url_for, flash, send_from_directory)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from PIL import Image
from models import db, Photo

main_bp = Blueprint('main', __name__)


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def create_thumbnail(filename, size=(400, 400)):
    """创建缩略图"""
    thumb_name = f'thumb_{filename}'
    img_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    thumb_path = os.path.join(current_app.config['UPLOAD_FOLDER'], thumb_name)
    try:
        img = Image.open(img_path)
        img.thumbnail(size, Image.LANCZOS)
        # 保持比例填充为正方形
        bg = Image.new('RGB', size, (30, 30, 30))
        offset = ((size[0] - img.width) // 2, (size[1] - img.height) // 2)
        bg.paste(img, offset)
        bg.save(thumb_path, quality=85)
        return thumb_name
    except Exception:
        return filename


@main_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 24
    photos = Photo.query.order_by(Photo.uploaded_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False)
    return render_template('index.html', photos=photos)


@main_bp.route('/photo/<int:photo_id>')
def photo_detail(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    photo.views += 1
    db.session.commit()
    return render_template('photo_detail.html', photo=photo)


@main_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()

        if not title:
            flash('请填写图片标题。', 'danger')
            return render_template('upload.html')

        if 'photo' not in request.files:
            flash('请选择要上传的图片。', 'danger')
            return render_template('upload.html')

        file = request.files['photo']
        if file.filename == '':
            flash('请选择要上传的图片。', 'danger')
            return render_template('upload.html')

        if file and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            unique_name = f'{uuid.uuid4().hex}.{ext}'
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'],
                                    unique_name)
            file.save(filepath)

            # 生成缩略图
            thumb = create_thumbnail(unique_name)

            photo = Photo(
                title=title,
                description=description,
                filename=unique_name,
                thumbnail=thumb,
                user_id=current_user.id
            )
            db.session.add(photo)
            db.session.commit()
            flash('图片上传成功！🎉', 'success')
            return redirect(url_for('main.photo_detail', photo_id=photo.id))
        else:
            flash('不支持的文件格式。支持: png, jpg, jpeg, gif, webp, bmp',
                  'danger')

    return render_template('upload.html')


@main_bp.route('/photo/<int:photo_id>/delete', methods=['POST'])
@login_required
def delete_photo(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    if photo.user_id != current_user.id:
        flash('您只能删除自己的图片。', 'danger')
        return redirect(url_for('main.photo_detail', photo_id=photo_id))

    # 删除文件
    upload_folder = current_app.config['UPLOAD_FOLDER']
    try:
        os.remove(os.path.join(upload_folder, photo.filename))
        if photo.thumbnail and photo.thumbnail != photo.filename:
            os.remove(os.path.join(upload_folder, photo.thumbnail))
    except OSError:
        pass

    db.session.delete(photo)
    db.session.commit()
    flash('图片已删除。', 'info')
    return redirect(url_for('main.index'))


@main_bp.route('/photo/<int:photo_id>/like', methods=['POST'])
@login_required
def like_photo(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    photo.likes += 1
    db.session.commit()
    return {'likes': photo.likes}


@main_bp.route('/my-photos')
@login_required
def my_photos():
    page = request.args.get('page', 1, type=int)
    photos = Photo.query.filter_by(user_id=current_user.id)\
        .order_by(Photo.uploaded_at.desc())\
        .paginate(page=page, per_page=24, error_out=False)
    return render_template('my_photos.html', photos=photos)


@main_bp.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
