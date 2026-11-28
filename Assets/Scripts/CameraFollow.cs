using UnityEngine;

public class CameraFollow : MonoBehaviour
{
    public Transform target;
    [Range(0f, 1f)] public float smoothSpeed = 0.125f;
    public Vector3 offset;

    private void LateUpdate()
    {
        if (target == null)
        {
            return;
        }

        Vector3 position = transform.position;
        float blend = 1f - Mathf.Pow(1f - smoothSpeed, Time.deltaTime / 0.02f);
        position.x = Mathf.Lerp(position.x, target.position.x + offset.x, blend);
        transform.position = position;
    }
}
