import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { Files, formData } from './utils.js';

const uploadFiles = async ({ parentFolderId, files }) => {
    const url = `/file/upload`;

    return wrapResponse(
        fetch(url, {
            method: 'POST',
            headers: generateRequestHeaders({
                contentType: null,
            }),
            body: formData({
                parent_folder_id: parentFolderId,
                files: new Files(files),
            }),
        }),
    );
};

export { uploadFiles };
